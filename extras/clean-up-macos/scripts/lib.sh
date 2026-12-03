#!/bin/bash

CU_LOG_DIR="${CU_LOG_DIR:-$HOME/Library/Logs/ai-os-clean-up}"
CU_LOG="$CU_LOG_DIR/health.log"

cu_read_mem() {
  CU_PAGE=$(sysctl -n hw.pagesize 2>/dev/null || echo 4096)
  CU_RAM_MB=$(( $(sysctl -n hw.memsize) / 1048576 ))

  local metric value
  while IFS='=' read -r metric value; do
    case "$value" in ''|*[!0-9]*) continue ;; esac
    case "$metric" in CU_P_FREE|CU_P_ACTIVE|CU_P_INACTIVE|CU_P_SPEC|CU_P_WIRED|CU_P_COMP|CU_P_FILE) printf -v "$metric" '%s' "$value" ;; esac
  done < <(vm_stat | awk -F: '
    /Pages free/                   {gsub(/[ .]/,"",$2); print "CU_P_FREE="$2}
    /Pages active/                 {gsub(/[ .]/,"",$2); print "CU_P_ACTIVE="$2}
    /Pages inactive/               {gsub(/[ .]/,"",$2); print "CU_P_INACTIVE="$2}
    /Pages speculative/            {gsub(/[ .]/,"",$2); print "CU_P_SPEC="$2}
    /Pages wired down/             {gsub(/[ .]/,"",$2); print "CU_P_WIRED="$2}
    /occupied by compressor/       {gsub(/[ .]/,"",$2); print "CU_P_COMP="$2}
    /File-backed pages/            {gsub(/[ .]/,"",$2); print "CU_P_FILE="$2}
  ')
  : "${CU_P_FREE:=0}" "${CU_P_ACTIVE:=0}" "${CU_P_INACTIVE:=0}" "${CU_P_SPEC:=0}"
  : "${CU_P_WIRED:=0}" "${CU_P_COMP:=0}" "${CU_P_FILE:=0}"

  CU_FREE_MB=$(( (CU_P_FREE + CU_P_SPEC) * CU_PAGE / 1048576 ))
  CU_WIRED_MB=$(( CU_P_WIRED * CU_PAGE / 1048576 ))
  CU_COMP_MB=$(( CU_P_COMP * CU_PAGE / 1048576 ))
  CU_ACTIVE_MB=$(( CU_P_ACTIVE * CU_PAGE / 1048576 ))
  CU_INACTIVE_MB=$(( CU_P_INACTIVE * CU_PAGE / 1048576 ))
  CU_FILE_MB=$(( CU_P_FILE * CU_PAGE / 1048576 ))
  if [ "$CU_RAM_MB" -gt 0 ]; then CU_FREE_PCT=$(( CU_FREE_MB * 100 / CU_RAM_MB )); else CU_FREE_PCT=0; fi

  CU_SWAP_MB=$(sysctl -n vm.swapusage 2>/dev/null | sed -E 's/.*used = ([0-9.]+)M.*/\1/' | cut -d. -f1)
  case "$CU_SWAP_MB" in ''|*[!0-9]*) CU_SWAP_MB=0 ;; esac

  CU_PRESSURE=$(sysctl -n kern.memorystatus_vm_pressure_level 2>/dev/null || echo 1)
  case "$CU_PRESSURE" in 4) CU_PRESSURE_NAME="critical" ;; 2) CU_PRESSURE_NAME="warning" ;; *) CU_PRESSURE_NAME="normal" ;; esac
  CU_SYS_FREE_PCT=$(memory_pressure 2>/dev/null | sed -nE 's/.*free percentage: ([0-9]+)%.*/\1/p' | head -1)
  case "$CU_SYS_FREE_PCT" in ''|*[!0-9]*) CU_SYS_FREE_PCT=0 ;; esac

  CU_UPTIME=$(uptime | sed -E 's/.*up +(.*), +[0-9]+ +users?.*/\1/' | sed 's/^ *//')
}

cu_ancestors() {
  local p=$$ out=""
  while [ -n "$p" ] && [ "$p" -gt 1 ] 2>/dev/null; do
    out="$out $p"
    p=$(ps -o ppid= -p "$p" 2>/dev/null | tr -d ' ')
  done
  echo "$out"
}

cu_garbage() {
  local skip; skip="$(cu_ancestors)"
  ps -U "$(id -u)" -o pid=,ppid=,rss=,etime=,command= | awk -v skip="$skip" '
    BEGIN { n = split(skip, s, " "); for (i = 1; i <= n; i++) skipmap[s[i]] = 1 }
    {
      pid = $1; ppid = $2; rss = $3; et = $4
      cmd = ""; for (i = 5; i <= NF; i++) cmd = cmd $i " "
      if (pid in skipmap) next
      if (pid + 0 <= 1) next
      if (ppid + 0 != 1) next

      lc = tolower(cmd); cls = ""
      if (lc ~ /(claude-mem|chroma-mcp|worker-service\.cjs)/) next

      if (index(lc, "--headless") > 0)                          cls = "headless-browser"
      else if (lc ~ /headless_shell/)                           cls = "headless-browser"
      else if (lc ~ /(^|\/)(chromedriver|geckodriver|msedgedriver|operadriver)( |$)/) cls = "webdriver"
      else if (ppid + 0 == 1 && lc ~ /(playwright|puppeteer)/)  cls = "orphan-automation"
      

      if (cls == "") next
      if (cls != "headless-browser" && lc ~ /(^|\/)claude( |$)/) next

      printf "%s|%s|%s|%s|%s|%s\n", pid, ppid, rss, et, cls, cmd
    }'
}

cu_freeable() {
  ps -Ao rss=,etime=,command= | awk '
    function secs(e,   p, n, d, h, m, s) {
      d = 0
      if (e ~ /-/) { split(e, p, "-"); d = p[1]; e = p[2] }
      n = split(e, p, ":")
      if (n == 3) { h = p[1]; m = p[2]; s = p[3] } else { h = 0; m = p[1]; s = p[2] }
      return d * 86400 + h * 3600 + m * 60 + s
    }
    {
      rss = $1; et = $2
      cmd = ""; for (i = 3; i <= NF; i++) cmd = cmd $i " "
      lc = tolower(cmd); fam = ""
      if (index(lc, "brave browser") > 0)          fam = "Brave"
      else if (index(lc, "google chrome") > 0)     fam = "Chrome"
      else if (index(lc, "antigravity") > 0)       fam = "Antigravity IDE"
      else if (index(lc, "visual studio code") > 0 || index(lc, "/code helper") > 0) fam = "VS Code"
      else if (index(lc, "safari") > 0)            fam = "Safari"
      else if (index(lc, "slack") > 0)             fam = "Slack"
      else if (index(lc, "docker") > 0)            fam = "Docker"
      else if (lc ~ /(^|\/)claude( |$)/ || lc ~ /(claude-mem|chroma-mcp|\.claude\/plugins)/) fam = "Claude Code"
      if (fam == "") next
      mb[fam] += rss / 1024; cnt[fam]++
      t = secs(et); if (t > old[fam]) old[fam] = t
    }
    END { for (f in mb) printf "%.0f|%d|%d|%s\n", mb[f], cnt[f], old[f], f }
  ' | sort -t'|' -k1 -rn
}

cu_read_display() {
  local sp; sp="$(system_profiler SPDisplaysDataType 2>/dev/null)"
  CU_DISPLAYS=$(printf '%s\n' "$sp" | grep -c "Resolution:")
  CU_EXT_RES=$(printf '%s\n' "$sp" | grep "Resolution:" | grep -v "Retina" | head -1 | sed -E 's/.*Resolution: ([0-9]+ x [0-9]+).*/\1/')
  [ -z "$CU_EXT_RES" ] && CU_EXT_RES="none"
  local batt; batt="$(pmset -g batt 2>/dev/null)"
  CU_POWER=$(printf '%s\n' "$batt" | head -1 | sed -E "s/.*drawing from '(.*)'.*/\1/")
  CU_BATT_PCT=$(printf '%s\n' "$batt" | sed -nE 's/.*[^0-9]([0-9]+)%.*/\1/p' | head -1)
  : "${CU_POWER:=unknown}" "${CU_BATT_PCT:=0}"
}

cu_human_age() {
  local s="$1"
  if   [ "$s" -ge 86400 ]; then echo "$((s / 86400))d $((s % 86400 / 3600))h"
  elif [ "$s" -ge 3600 ];  then echo "$((s / 3600))h $((s % 3600 / 60))m"
  else echo "$((s / 60))m"; fi
}

cu_read_system() {
  CU_CORES=$(sysctl -n hw.ncpu)
  CU_LOAD=$(sysctl -n vm.loadavg | awk '{print $2}')
  CU_LOAD_PCT=$(awk -v l="$CU_LOAD" -v c="$CU_CORES" 'BEGIN{printf "%.0f", l/c*100}')

  CU_GPU=$(ioreg -r -d 1 -w 0 -c AGXAccelerator 2>/dev/null \
    | grep -o '"Device Utilization %"=[0-9]*' | head -1 | cut -d= -f2)
  case "$CU_GPU" in ''|*[!0-9]*) CU_GPU=0 ;; esac

  if pmset -g therm 2>/dev/null | grep -q "No thermal warning"; then
    CU_THERMAL="none"; CU_THERMAL_N=0
  else
    CU_THERMAL="throttling"; CU_THERMAL_N=1
  fi

  CU_DISK_GB=$(df -g / 2>/dev/null | tail -1 | awk '{print $4}')
  case "$CU_DISK_GB" in ''|*[!0-9]*) CU_DISK_GB=0 ;; esac

  CU_UPDAYS=$(ps -o etime= -p 1 2>/dev/null | awk -F- '{print ($2 != "") ? $1 : 0}' | tr -d ' ')
  case "$CU_UPDAYS" in ''|*[!0-9]*) CU_UPDAYS=0 ;; *) CU_UPDAYS=$((10#$CU_UPDAYS)) ;; esac

  CU_IDE_WINDOWS=$(ps -Ao command= | grep -c 'anthropic\.claude-code')
  CU_TERM_SESSIONS=$(ps -Ao tty=,command= | awk '$1 != "??" && $0 ~ /(^|\/)claude( |$)/' | grep -c .)
  CU_SESSIONS=$(( CU_IDE_WINDOWS + CU_TERM_SESSIONS ))

  CU_BROWSER=$(ps -Ao command= | grep -c 'Brave Browser')
  CU_BROWSER_MB=$(ps -Ao rss=,command= | awk '/Brave Browser/ {s+=$1} END {printf "%.0f", s/1024}')
  case "$CU_BROWSER_MB" in ''|*[!0-9]*) CU_BROWSER_MB=0 ;; esac
}

cu_icon() {
  local v="$1" warn="$2" crit="$3" dir="${4:-hi}"
  if [ "$dir" = "lo" ]; then
    if [ "$v" -le "$crit" ]; then echo "🔴"; elif [ "$v" -le "$warn" ]; then echo "⚠️"; else echo "✅"; fi
  else
    if [ "$v" -ge "$crit" ]; then echo "🔴"; elif [ "$v" -ge "$warn" ]; then echo "⚠️"; else echo "✅"; fi
  fi
}
