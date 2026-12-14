#!/usr/bin/env bash
# Deterministic GitHub Actions deployment watcher for not-a-toe.
# Polls with a bounded registration wait until the workflow run for the target
# commit (default: HEAD) is registered, then polls run status to completion with
# interactive prompts disabled, bounded retries on transient GitHub API errors,
# and bounded queue/total wait timeouts (exiting 124 on timeout, 1 on failure).

set -euo pipefail

export GH_PROMPT_DISABLED=1

require_uint() {
  local name="$1"
  local value="$2"
  local min_val="${3:-0}"
  if [[ ! "$value" =~ ^[0-9]+$ ]] || (( value < min_val )); then
    echo "Error: $name must be an integer >= $min_val (got '$value')." >&2
    exit 1
  fi
}

REGISTER_TIMEOUT_SECS="${WATCH_DEPLOY_REGISTER_TIMEOUT_SECS:-60}"
REGISTER_POLL_SECS="${WATCH_DEPLOY_REGISTER_POLL_SECS:-3}"
POLL_INTERVAL="${WATCH_DEPLOY_POLL_SECS:-5}"
QUEUE_TIMEOUT_SECS="${WATCH_DEPLOY_QUEUE_TIMEOUT_SECS:-180}"
# Exceeds build (~30-65s) + actions/deploy-pages@v4 default timeout (600s) + runner
# overhead so a deploy-pages timeout reports its actual 'failure' conclusion cleanly.
MAX_WAIT_SECS="${WATCH_DEPLOY_TIMEOUT_SECS:-720}"

require_uint WATCH_DEPLOY_REGISTER_TIMEOUT_SECS "$REGISTER_TIMEOUT_SECS" 0
require_uint WATCH_DEPLOY_REGISTER_POLL_SECS "$REGISTER_POLL_SECS" 1
require_uint WATCH_DEPLOY_POLL_SECS "$POLL_INTERVAL" 1
require_uint WATCH_DEPLOY_QUEUE_TIMEOUT_SECS "$QUEUE_TIMEOUT_SECS" 0
require_uint WATCH_DEPLOY_TIMEOUT_SECS "$MAX_WAIT_SECS" 0

TARGET_REF="HEAD"
EXPECT_RUN=0
case "${WATCH_DEPLOY_EXPECT_RUN:-0}" in
  1|true|TRUE|yes|YES) EXPECT_RUN=1 ;;
  0|false|FALSE|no|NO|"") EXPECT_RUN=0 ;;
  *)
    echo "Error: WATCH_DEPLOY_EXPECT_RUN must be 0/1/true/false (got '${WATCH_DEPLOY_EXPECT_RUN}')." >&2
    exit 1
    ;;
esac

POSITIONAL_SET=0
while (( $# > 0 )); do
  case "$1" in
    --expect-run)
      EXPECT_RUN=1
      shift
      ;;
    --)
      shift
      if (( $# > 1 )) || (( $# == 1 && POSITIONAL_SET == 1 )); then
        echo "Usage: watch-deploy.sh [--expect-run] [commit-ref]" >&2
        exit 2
      fi
      if (( $# == 1 )); then
        TARGET_REF="$1"
        POSITIONAL_SET=1
      fi
      break
      ;;
    -*)
      echo "Error: Unknown option '$1'. Usage: watch-deploy.sh [--expect-run] [commit-ref]" >&2
      exit 2
      ;;
    *)
      if (( POSITIONAL_SET == 1 )); then
        echo "Usage: watch-deploy.sh [--expect-run] [commit-ref]" >&2
        exit 2
      fi
      TARGET_REF="$1"
      POSITIONAL_SET=1
      shift
      ;;
  esac
done

if ! COMMIT="$(git rev-parse --verify --end-of-options "${TARGET_REF}^{commit}" 2>/dev/null)"; then
  echo "Error: Unable to resolve commit '$TARGET_REF'." >&2
  exit 1
fi
SITE_PATHS_RE='^(content/|data/|assets/|build\.mjs$|style\.css$|package.*\.json$|\.github/workflows/deploy\.yml$)'

if (( EXPECT_RUN == 0 )) && ! git diff-tree --no-commit-id --name-only -r "$COMMIT" | grep -qE "$SITE_PATHS_RE"; then
  EXISTING_RUN="$(gh run list --commit "$COMMIT" --limit 1 --json databaseId --jq '.[0].databaseId // empty' </dev/null || true)"
  if [[ -z "$EXISTING_RUN" ]]; then
    echo "No site-input changes in commit $COMMIT; GitHub Pages deploy not required (skipped)."
    exit 0
  fi
fi

ERR_FILE="$(mktemp)"
trap 'rm -f "$ERR_FILE"' EXIT

clean_err() {
  tr '\r\n\t' '   ' < "$ERR_FILE" | tr -s ' ' | sed 's/^ //; s/ $//'
}

run_jobs_summary() {
  local raw
  raw="$(gh run view "$RUN_ID" --json jobs --jq '[.jobs[] | select(.status != "completed" or .conclusion != "success") | "\(.name)=\((.conclusion | select(. != null and . != "")) // .status)" + (([.steps[]? | select(.status != "completed" or (.conclusion != "success" and .conclusion != "skipped")) | "\(.name):\((.conclusion | select(. != null and . != "")) // .status)"] | if length > 0 then "(" + join(",") + ")" else "" end))] | join(", ")' </dev/null 2>/dev/null || true)"
  printf '%s' "$raw" | tr '\r\n\t' '   ' | tr -s ' ' | sed 's/^ //; s/ $//'
}

RUN_ID=""
LAST_REG_ERR=""
REG_START="$SECONDS"

while true; do
  RUN_ID=""
  : > "$ERR_FILE"
  if RUN_ID="$(gh run list --commit "$COMMIT" --limit 1 --json databaseId --jq '.[0].databaseId // empty' </dev/null 2>"$ERR_FILE")"; then
    LAST_REG_ERR=""
    if [[ -n "$RUN_ID" ]]; then
      break
    fi
  else
    RUN_ID=""
    LAST_REG_ERR="$(clean_err)"
  fi

  REG_ELAPSED=$((SECONDS - REG_START))
  if (( REG_ELAPSED >= REGISTER_TIMEOUT_SECS )); then
    echo "Error: No GitHub Actions workflow run registered for commit $COMMIT after ${REG_ELAPSED}s (webhook delivery may be delayed or GitHub Actions degraded; check 'gh run list --commit $COMMIT' before triggering manually)${LAST_REG_ERR:+ [last API error: $LAST_REG_ERR]}." >&2
    exit 124
  fi

  SLEEP_FOR="$REGISTER_POLL_SECS"
  REMAINING=$((REGISTER_TIMEOUT_SECS - REG_ELAPSED))
  if (( SLEEP_FOR > REMAINING )); then
    SLEEP_FOR="$REMAINING"
  fi
  if (( SLEEP_FOR > 0 )); then
    sleep "$SLEEP_FOR"
  fi
done

echo "Watching GitHub Actions run $RUN_ID for commit $COMMIT..."

MAX_API_ERRORS=6
CONSECUTIVE_API_ERRORS=0
WATCH_START="$SECONDS"
STALLED_SINCE=""

while true; do
  STATUS=""
  CONCLUSION=""
  RUN_URL=""
  : > "$ERR_FILE"

  if RUN_INFO="$(gh run view "$RUN_ID" --json status,conclusion,url --jq '[.status, (.conclusion // "none"), (.url // "")] | join("|")' </dev/null 2>"$ERR_FILE")"; then
    IFS='|' read -r STATUS CONCLUSION RUN_URL <<< "$RUN_INFO"
  fi

  if [[ -z "$STATUS" ]]; then
    CONSECUTIVE_API_ERRORS=$((CONSECUTIVE_API_ERRORS + 1))
    ERR_MSG="$(clean_err)"
    if (( CONSECUTIVE_API_ERRORS >= MAX_API_ERRORS )); then
      echo "Error: Failed to query GitHub Actions run $RUN_ID after $CONSECUTIVE_API_ERRORS consecutive API errors${ERR_MSG:+: $ERR_MSG}" >&2
      exit 1
    fi
    ELAPSED=$((SECONDS - WATCH_START))
    if (( ELAPSED >= MAX_WAIT_SECS )); then
      echo "Error: Timed out after ${ELAPSED}s waiting for GitHub Actions run $RUN_ID (last query failed${ERR_MSG:+: $ERR_MSG})." >&2
      exit 124
    fi
    BACKOFF_SECS=$((POLL_INTERVAL * CONSECUTIVE_API_ERRORS))
    REMAINING=$((MAX_WAIT_SECS - ELAPSED))
    if (( BACKOFF_SECS > REMAINING )); then
      BACKOFF_SECS="$REMAINING"
    fi
    echo "Warning: Transient error querying run $RUN_ID ($CONSECUTIVE_API_ERRORS/$MAX_API_ERRORS)${ERR_MSG:+: $ERR_MSG}; retrying in ${BACKOFF_SECS}s..." >&2
    if (( BACKOFF_SECS > 0 )); then
      sleep "$BACKOFF_SECS"
    fi
    continue
  fi

  CONSECUTIVE_API_ERRORS=0

  if [[ "$STATUS" == "completed" ]]; then
    if [[ "$CONCLUSION" == "success" ]]; then
      echo "GitHub Actions run $RUN_ID completed with 'success'${RUN_URL:+ ($RUN_URL)}."
      exit 0
    fi
    JOB_SUMMARY="$(run_jobs_summary)"
    echo "Error: GitHub Actions run $RUN_ID completed with '$CONCLUSION'${JOB_SUMMARY:+ [$JOB_SUMMARY]}${RUN_URL:+ ($RUN_URL)}." >&2
    exit 1
  fi

  NOW="$SECONDS"
  ELAPSED=$((NOW - WATCH_START))

  case "$STATUS" in
    queued|requested|waiting|pending)
      if [[ -z "$STALLED_SINCE" ]]; then
        STALLED_SINCE="$NOW"
      fi
      QUEUE_ELAPSED=$((NOW - STALLED_SINCE))
      if (( QUEUE_ELAPSED >= QUEUE_TIMEOUT_SECS )); then
        JOB_SUMMARY="$(run_jobs_summary)"
        echo "Error: GitHub Actions run $RUN_ID remained '$STATUS' for ${QUEUE_ELAPSED}s (limit ${QUEUE_TIMEOUT_SECS}s)${JOB_SUMMARY:+ [$JOB_SUMMARY]}${RUN_URL:+ ($RUN_URL)}; GitHub Actions queue/runners appear degraded." >&2
        exit 124
      fi
      ;;
    *)
      STALLED_SINCE=""
      ;;
  esac

  if (( ELAPSED >= MAX_WAIT_SECS )); then
    JOB_SUMMARY="$(run_jobs_summary)"
    echo "Error: Timed out after ${ELAPSED}s waiting for GitHub Actions run $RUN_ID to complete (last status: '$STATUS', limit ${MAX_WAIT_SECS}s)${JOB_SUMMARY:+ [$JOB_SUMMARY]}${RUN_URL:+ ($RUN_URL)}." >&2
    exit 124
  fi

  SLEEP_FOR="$POLL_INTERVAL"
  REMAINING=$((MAX_WAIT_SECS - ELAPSED))
  if (( SLEEP_FOR > REMAINING )); then
    SLEEP_FOR="$REMAINING"
  fi
  if [[ -n "$STALLED_SINCE" ]]; then
    QUEUE_REMAINING=$((QUEUE_TIMEOUT_SECS - (NOW - STALLED_SINCE)))
    if (( SLEEP_FOR > QUEUE_REMAINING )); then
      SLEEP_FOR="$QUEUE_REMAINING"
    fi
  fi
  if (( SLEEP_FOR > 0 )); then
    sleep "$SLEEP_FOR"
  fi
done
