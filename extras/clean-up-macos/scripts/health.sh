#!/bin/bash
set -u
if [ "$(uname -s)" != "Darwin" ]; then
  echo "This cleanup package requires macOS." >&2
  exit 1
fi
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$DIR/lib.sh"

LOG_MODE=0; QUIET=0; DETAIL=0
for a in "$@"; do
  case "$a" in --log) LOG_MODE=1 ;; --quiet) QUIET=1 ;; --detail) DETAIL=1 ;; *) echo "unknown flag: $a" >&2; exit 2 ;; esac
done

cu_read_mem
cu_read_display
cu_read_system
GARBAGE="$(cu_garbage)"
FREEABLE="$(cu_freeable)"

GB_COUNT=0; GB_MB=0
if [ -n "$GARBAGE" ]; then
  GB_COUNT=$(printf '%s\n' "$GARBAGE" | grep -c .)
  GB_MB=$(printf '%s\n' "$GARBAGE" | awk -F'|' '{s+=$3} END {printf "%.0f", s/1024}')
fi

FREE_TOTAL=$(printf '%s\n' "$FREEABLE" | awk -F'|' '{s+=$1} END {printf "%.0f", s+0}')
FREE_GB=$(awk -v m="$FREE_TOTAL" 'BEGIN{printf "%.1f", m/1024}')
TOP_APPS=$(printf '%s\n' "$FREEABLE" | awk -F'|' '$1 >= 500 {printf "%s (%.1f GB), ", $4, $1/1024}' | sed 's/, $//')
TOP_SHORT=$(printf '%s\n' "$FREEABLE" | awk -F'|' '$1 >= 500 {printf "%s %.1f · ", $4, $1/1024}' | sed 's/ · $//')

if [ "$CU_PRESSURE" -ge 2 ] && [ "$FREE_TOTAL" -lt 1500 ]; then
  VERDICT="RESTART"
  ADVICE="few tracked apps to close (${FREE_TOTAL} MB); inspect Activity Monitor before deciding to restart"
elif [ "$CU_PRESSURE" -ge 2 ]; then
  VERDICT="ACT"
  ADVICE="close ${TOP_APPS:-nothing large is open}"
elif [ "$GB_COUNT" -gt 0 ]; then
  VERDICT="SWEEP"
  ADVICE="${GB_COUNT} review candidate(s); preview with: bash scripts/sweep.sh"
else
  VERDICT="OK"
  ADVICE="nothing to do"
fi

if [ "$LOG_MODE" -eq 1 ]; then
  mkdir -p "$CU_LOG_DIR"
  printf '%s | %-7s pressure=%-8s sysfree=%2s%% comp=%6sMB swap=%6sMB freeable=%6sMB garbage=%s load=%s/%s gpu=%s%% displays=%s power=%s/%s%% up=%sd\n' \
    "$(date '+%Y-%m-%d %H:%M')" "$VERDICT" "$CU_PRESSURE_NAME" "$CU_SYS_FREE_PCT" "$CU_COMP_MB" \
    "$CU_SWAP_MB" "$FREE_TOTAL" "$GB_COUNT" "$CU_LOAD" "$CU_CORES" "$CU_GPU" \
    "$CU_DISPLAYS" "$CU_POWER" "$CU_BATT_PCT" "$CU_UPDAYS" >> "$CU_LOG"
fi

[ "$QUIET" -eq 1 ] && exit 0

case "$CU_PRESSURE" in 4) I_MEM="🔴" ;; 2) I_MEM="⚠️" ;; *) I_MEM="✅" ;; esac
I_LOAD=$(cu_icon "$CU_LOAD_PCT" 70 110)
I_GPU=$(cu_icon "$CU_GPU" 60 85)
I_THERM=$(cu_icon "$CU_THERMAL_N" 1 1)
I_DISK=$(cu_icon "$CU_DISK_GB" 50 20 lo)
I_UP=$(cu_icon "$CU_UPDAYS" 3 7)
I_SESS=$(cu_icon "$CU_SESSIONS" 5 8)
I_BROW=$(cu_icon "$CU_BROWSER_MB" 2000 3500)
I_DISP=$([ "$CU_DISPLAYS" -ge 2 ] && echo "✅" || echo "⚠️")
I_SWEEP=$(cu_icon "$GB_COUNT" 1 1)

row() { printf '  %s  %-9s %-19s %s\n' "$1" "$2" "$3" "$4"; }

printf '\n  CLEAN-UP · %s · %s GB RAM · up %s\n' \
  "$(date '+%d.%m %H:%M')" "$((CU_RAM_MB / 1024))" "$CU_UPTIME"
printf '  ══════════════════════════════════════════════════════════\n'
row "$I_MEM"   "memory"   "$CU_PRESSURE_NAME"                       "${FREE_GB} GB closable${TOP_SHORT:+ · $TOP_SHORT}"
row "$I_LOAD"  "load"     "$CU_LOAD of $CU_CORES cores"             "${CU_LOAD_PCT}% load/core ratio"
row "$I_GPU"   "gpu"      "${CU_GPU}%"                              ""
row "$I_THERM" "thermal"  "$CU_THERMAL"                             ""
row "$I_DISK"  "disk"     "${CU_DISK_GB} GB free"                   ""
row "$I_UP"    "uptime"   "${CU_UPDAYS} days"                       "$([ "$CU_UPDAYS" -ge 3 ] && echo 'uptime alone does not require a restart' || echo '')"
row "$I_SESS"  "sessions" "$CU_SESSIONS windows"                    "$CU_IDE_WINDOWS in IDE + $CU_TERM_SESSIONS terminal$([ "$CU_SESSIONS" -ge 5 ] && echo ' · close the idle ones' || echo '')"
row "$I_BROW"  "browser"  "Brave $(awk -v m="$CU_BROWSER_MB" 'BEGIN{printf "%.1f GB", m/1024}')"  "$CU_BROWSER procs , not a tab count"
row "$I_SWEEP" "leftovers" "$([ "$GB_COUNT" -eq 0 ] && echo none || echo "$GB_COUNT procs")" "$([ "$GB_COUNT" -gt 0 ] && echo 'review with sweep.sh before deciding' || echo '')"
row "$I_DISP"  "displays" "$CU_DISPLAYS · ext $CU_EXT_RES"          ""
row "✅"       "power"    "$CU_POWER · ${CU_BATT_PCT}%"             ""
printf '\n  ──────────────────────────────────────────────────────────\n'
printf '  👉 %s , %s\n' "$VERDICT" "$ADVICE"

printf '\n'

[ "$DETAIL" -eq 0 ] && exit 0

printf 'MEMORY DETAIL\n'
printf '  system free   %9s%%   free + reclaimable, steady\n' "$CU_SYS_FREE_PCT"
printf '  pages free    %7s MB   volatile, refills with cache within seconds\n' "$CU_FREE_MB"
printf '  compressor    %7s MB   compressed memory; interpret with memory pressure\n' "$CU_COMP_MB"
printf '  wired         %7s MB   kernel, not freeable by closing anything\n' "$CU_WIRED_MB"
printf '  active        %7s MB\n' "$CU_ACTIVE_MB"
printf '  inactive      %7s MB   may be reclaimed by macOS\n' "$CU_INACTIVE_MB"
printf '  swap used     %7s MB   interpret alongside current memory pressure\n\n' "$CU_SWAP_MB"

printf 'FREEABLE BY APP\n'
if [ -z "$FREEABLE" ]; then printf '  (nothing significant open)\n\n'; else
  printf '%s\n' "$FREEABLE" | while IFS='|' read -r mb cnt old fam; do
    printf '  %-18s %6s MB  %3s procs  oldest %s\n' "$fam" "$mb" "$cnt" "$(cu_human_age "$old")"
  done; printf '\n'
fi

printf 'AUTOMATION REVIEW CANDIDATES\n'
if [ -z "$GARBAGE" ]; then printf '  none\n\n'; else
  printf '%s\n' "$GARBAGE" | while IFS='|' read -r pid ppid rss et cls cmd; do
    printf '  %-22s pid=%-7s %5s MB  up %-12s %s\n' "$cls" "$pid" "$((rss / 1024))" "$et" "$(echo "$cmd" | cut -c1-55)"
  done; printf '\n'
fi
