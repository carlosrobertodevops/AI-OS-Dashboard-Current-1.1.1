#!/bin/bash
set -u
if [ "$(uname -s)" != "Darwin" ]; then
  echo "This cleanup package requires macOS." >&2
  exit 1
fi
if [ "$(id -u)" -eq 0 ]; then echo "Run Cleanup as your ordinary user, without sudo." >&2; exit 1; fi
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$DIR/lib.sh"
ACTION_LOG="$CU_LOG_DIR/actions.log"

APPLY=0; QUIET=0
for a in "$@"; do
  case "$a" in
    --apply) APPLY=1 ;;
    --quiet) QUIET=1 ;;
    *) echo "unknown flag: $a" >&2; exit 2 ;;
  esac
done
say() { [ "$QUIET" -eq 1 ] || printf '%s\n' "$*"; }
[ "$APPLY" -eq 0 ] || mkdir -p "$CU_LOG_DIR"

GARBAGE="$(cu_garbage)"
if [ -z "$GARBAGE" ]; then
  say "sweep: nothing in the review candidates. No matching detached automation found."
else
  say "sweep: $(printf '%s\n' "$GARBAGE" | grep -c .) process(es) in the review candidates"
  printf '%s\n' "$GARBAGE" | while IFS='|' read -r pid ppid rss et cls cmd; do
    short="$(echo "$cmd" | cut -c1-70)"
    if [ "$APPLY" -eq 0 ]; then
      say "  WOULD STOP  $cls  pid=$pid  $((rss / 1024))MB  up $et  $short"
      continue
    fi
    # Re-check identity immediately before signalling. Preview output can age.
    fresh="$(cu_garbage | awk -F'|' -v wanted="$pid" '$1 == wanted {print; exit}')"
    if [ "$fresh" != "$pid|$ppid|$rss|$et|$cls|$cmd" ]; then
      # RSS and elapsed time may change. Match PID, parent, class and full command.
      stable="$(printf '%s\n' "$fresh" | awk -F'|' '{print $1 "|" $2 "|" $5 "|" $6}')"
      if [ "$stable" != "$pid|$ppid|$cls|$cmd" ]; then say "  SKIP changed candidate pid=$pid"; continue; fi
    fi
    owner="$(ps -p "$pid" -o uid= 2>/dev/null | tr -d ' ')"
    [ "$owner" = "$(id -u)" ] || { say "  SKIP ownership unavailable or changed pid=$pid"; continue; }
    started="$(ps -p "$pid" -o lstart= 2>/dev/null)"
    [ -n "$started" ] || { say "  SKIP missing candidate pid=$pid"; continue; }
    if ! kill -TERM "$pid" 2>/dev/null; then say "  SKIP could not signal pid=$pid"; continue; fi
    gone=0
    for _ in 1 2 3 4 5 6 7 8 9 10; do
      kill -0 "$pid" 2>/dev/null || { gone=1; break; }
      sleep 0.3
    done
    if [ "$gone" -eq 0 ]; then
      [ "$(ps -p "$pid" -o lstart= 2>/dev/null)" = "$started" ] || { say "  SKIP changed process pid=$pid"; continue; }
      if ! kill -KILL "$pid" 2>/dev/null; then say "  SKIP could not stop pid=$pid"; continue; fi; how="KILL"
    else how="TERM"; fi
    say "  killed($how)  $cls  pid=$pid  $((rss / 1024))MB  $short"
    printf '%s | %s | %s | pid=%s ppid=%s rss=%sMB up=%s | %s\n' \
      "$(date '+%Y-%m-%d %H:%M')" "$how" "$cls" "$pid" "$ppid" "$((rss / 1024))" "$et" "$cmd" >> "$ACTION_LOG"
  done
fi

[ "$APPLY" -eq 0 ] && say "" && say "Dry run. Re-run with --apply to stop the reviewed candidates."
exit 0
