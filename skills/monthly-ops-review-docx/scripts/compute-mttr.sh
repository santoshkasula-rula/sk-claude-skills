#!/usr/bin/env bash
# Deterministically compute MTTR ("time to Stable") across a set of Datadog
# incidents already fetched by the model via get_datadog_incident (with
# include_timeline: true) — this script does NOT call Datadog's API itself;
# it consumes that pre-fetched JSON as input, requiring no Datadog auth.
#
# Rationale: per .claude/rules/skill-determinism.md, this is exactly the
# kind of deterministic parsing/arithmetic that belongs in a script, not
# free-form model reasoning — matching a literal timeline string (or a
# secondary heuristic), computing a duration, and averaging across a
# possibly-large set is mechanical, and a model self-auditing its own tally
# is a weaker check than a script that can't miscount.
#
# Usage: compute-mttr.sh <incidents.json>
#    or: compute-mttr.sh < incidents.json   (stdin, kept for callers that
#        already have the data in hand rather than on disk — e.g. this
#        skill's own SKILL.md invocation, which pipes model-fetched JSON
#        straight in via a heredoc rather than writing it to a file first)
# A file path argument is the primary, recommended interface per
# .claude/rules/skill-determinism.md's preference for already-known state
# to be passed as files rather than long arg lists or stdin — it also
# makes this script trivially reusable and independently testable against
# a saved fixture (`bash compute-mttr.sh incidents.json`, repeatable,
# rather than re-pasting a heredoc every run).
# Input: a JSON array of incident objects, each shaped like:
#   {
#     "id": "881",
#     "created": "2026-07-28T16:58:47.958673Z",
#     "timeline": [
#       {"timestamp": "2026-07-28T19:56:42Z", "content": "state changed from active to stable", "important": true},
#       {"timestamp": "...", "content": "...", "author": "Some Person", "comment": "..."}
#     ]
#   }
# ("created" and "timeline[].timestamp" accept ISO 8601 with or without
# fractional seconds. "important"/"author" are optional per entry — a
# missing "author" is treated the same as author: null.)
#
# Output (stdout): a single JSON object:
#   {
#     "total_incidents": N,
#     "included_count": N,
#     "excluded_count": N,
#     "average_seconds": N or null (null if included_count is 0),
#     "incidents": [
#       {"id": "...", "included": true, "match_type": "exact"|"heuristic", "duration_seconds": N},
#       {"id": "...", "included": false, "reason": "no_active_to_stable_transition_found"},
#       {"id": "...", "included": false, "reason": "...", "near_miss": "..."},
#       {"id": "...", "included": false, "match_type": "exact"|"heuristic", "reason": "match_found_missing_timestamp_data"},
#       {"id": "...", "included": false, "match_type": "exact"|"heuristic", "reason": "match_found_negative_duration"}
#     ]
#   }
# ("near_miss" appears only on an excluded incident whose timeline has an
# important:true entry mentioning both "active" and "stable" but with a
# non-null author — surfaced for manual review rather than silently
# excluded, in case that's actually a system-generated entry Datadog gave
# a bot identity to instead of leaving author null. It never causes
# inclusion on its own.
#
# "match_found_missing_timestamp_data" and "match_found_negative_duration"
# both carry "match_type" (unlike the other two exclusion reasons, which
# have no match at all) — a wording/heuristic transition WAS identified in
# the text, but the timestamp data needed to compute a duration was either
# absent ("created" or the matched entry's own "timestamp" missing) or
# nonsensical (the matched timestamp precedes "created" — clock skew, bad
# data, or a match on a stale/earlier active/stable mention). Both are
# reported distinctly from "no_active_to_stable_transition_found" so a
# reviewer doesn't misread "a transition candidate existed but its data was
# bad" as "no transition existed at all," and neither is silently averaged
# into average_seconds.)
#
# Exit codes: 0=success, 1=invalid input JSON (including a jq runtime
# failure while computing, e.g. a timestamp that isn't valid ISO 8601),
# 4=jq not installed, 5=usage error (a given file path does not exist or
# is not readable)

set -uo pipefail

if ! command -v jq >/dev/null 2>&1; then
  printf '{"error":"missing_dependency","message":"jq is required but not installed"}\n'
  exit 4
fi

if [[ $# -gt 1 ]]; then
  jq -n --arg count "$#" \
    '{"error":"usage_error","message":("expected at most 1 argument (a file path), got " + $count)}'
  exit 5
fi

if [[ $# -eq 1 ]]; then
  INPUT_FILE="$1"
  if [[ ! -r "$INPUT_FILE" ]]; then
    jq -n --arg path "$INPUT_FILE" \
      '{"error":"usage_error","message":("file not found or not readable: " + $path)}'
    exit 5
  fi
  INPUT=$(cat "$INPUT_FILE")
else
  INPUT=$(cat)
fi

if ! printf '%s' "$INPUT" | jq -e 'type == "array"' >/dev/null 2>&1; then
  printf '{"error":"invalid_input","message":"stdin must be a JSON array of incident objects"}\n'
  exit 1
fi

JQ_OUT=$(printf '%s' "$INPUT" | jq '
  # Strip fractional seconds — fromdateiso8601 only accepts whole seconds
  # (verified against a real incident timestamp with fractional seconds).
  def to_epoch: sub("\\.[0-9]+Z$"; "Z") | fromdateiso8601;

  def is_exact_match: (.content // "") == "state changed from active to stable";

  # System-generated state-change markers have important:true and no
  # author (verified against a real incident timeline) — distinct from a
  # human comment. Match loosely on wording as a fallback for the exact
  # string, in case Datadog ever rephrases it. A plain substring
  # contains("active")/contains("stable") is not enough: "stable" is a
  # substring of "unstable", and checking presence of both words with no
  # order requirement would also accept a regression (stable -> active) or
  # a non-resolving transition (active -> unstable) as if it were an
  # active -> stable resolution. \b anchors each word so "unstable",
  # "inactive", and "reactive" are excluded, and requiring "active" to
  # appear before "stable" in the string enforces transition direction.
  # (No apostrophes in this comment block — it lives inside the
  # single-quoted jq program handed to bash below, and an apostrophe here
  # would close that quoting early.)
  def mentions_active_to_stable:
    (.content // "") | test("\\bactive\\b.*\\bstable\\b"; "is");

  def is_heuristic_match:
    (.important == true) and (.author == null) and mentions_active_to_stable;

  # Same wording/important match as above but WITHOUT the author==null
  # requirement — used only to surface a near-miss on incidents that would
  # otherwise be silently excluded, in case Datadog ever populates author
  # with a bot identity (rather than omitting it/leaving it null) for a
  # genuinely system-generated entry. This never causes an incident to be
  # *included* on its own; it only makes an exclusion visible for review
  # instead of unexplained.
  def is_near_miss:
    (.important == true) and (.author != null) and mentions_active_to_stable;

  map(
    . as $incident
    # Sort chronologically before picking a match — the API does not
    # document timeline order as chronological, and if a later restatement
    # of "active to stable" (a flap, or an edited/inserted entry) happened
    # to come earlier in the raw array than the true first transition, an
    # unsorted `first` below could silently pick the wrong one. Entries
    # missing a timestamp sort to the end (a synthetic far-future
    # sentinel) rather than the start, so a missing timestamp cannot
    # preempt a real, dated match that should be picked first.
    | ($incident.timeline // [] | sort_by(.timestamp // "9999-12-31T23:59:59Z")) as $timeline
    | ($timeline | map(select(is_exact_match)) | first) as $exact
    | (if $exact then $exact else ($timeline | map(select(is_heuristic_match)) | first) end) as $match
    | (if $exact then "exact" else "heuristic" end) as $match_type
    | if $match and $incident.created and $match.timestamp then
        ($match.timestamp | to_epoch) as $match_epoch
        | ($incident.created | to_epoch) as $created_epoch
        # A match with a timestamp *before* creation is bad data (clock
        # skew, or a match on a stale/earlier active/stable mention), not a
        # real duration — exclude it visibly instead of silently pulling
        # average_seconds negative.
        | if $match_epoch >= $created_epoch then
            {
              id: $incident.id,
              included: true,
              match_type: $match_type,
              duration_seconds: ($match_epoch - $created_epoch)
            }
          else
            {
              id: $incident.id,
              included: false,
              match_type: $match_type,
              reason: "match_found_negative_duration"
            }
          end
      elif $match then
        # A wording/heuristic match was found, but "created" or the
        # matched entrys own timestamp is missing — this is NOT "no
        # transition found" (a transition candidate was identified in the
        # text); the timestamp data on that candidate is missing or
        # malformed, and needs a distinct reason so it is not misread as a
        # confirmed absence.
        {
          id: $incident.id,
          included: false,
          match_type: $match_type,
          reason: "match_found_missing_timestamp_data"
        }
      else
        ($timeline | map(select(is_near_miss)) | first) as $near_miss
        | {
          id: $incident.id,
          included: false,
          reason: (
            if ($incident.timeline // []) == [] then "no_timeline_data"
            else "no_active_to_stable_transition_found"
            end
          )
        } + (
          if $near_miss then
            {near_miss: "an entry mentions active/stable with important:true but has a non-null author — review whether this should have matched: \($near_miss.author)"}
          else {}
          end
        )
      end
  ) as $results
  | {
      total_incidents: ($results | length),
      included_count: ($results | map(select(.included)) | length),
      excluded_count: ($results | map(select(.included | not)) | length),
      average_seconds: (
        ($results | map(select(.included) | .duration_seconds)) as $durations
        | if ($durations | length) > 0 then (($durations | add) / ($durations | length)) else null end
      ),
      incidents: $results
    }
' 2>&1)
JQ_EXIT=$?

if [[ "$JQ_EXIT" -ne 0 ]]; then
  jq -n --arg detail "$JQ_OUT" \
    '{"error":"invalid_input","message":"jq failed while computing MTTR — likely a timestamp in \"created\" or a timeline entry that isn'"'"'t valid ISO 8601","detail":$detail}'
  exit 1
fi

printf '%s\n' "$JQ_OUT"
