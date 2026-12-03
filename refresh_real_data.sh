#!/bin/sh
# Rebuild the dashboard from real local Claude Fable 5.2 Code activity, then
# launch it. Run this from the package folder:
#
#   ./refresh_real_data.sh
#
# It reads ~/.claude (sessions, prompts, skills, agents, commands, plans and
# memory files), writes brain.json / panels.json / config.json into data/sample,
# and prints the local URL. Nothing outside the package folder is modified.
#
# Options are passed straight to build_real_data.py, for example:
#   ./refresh_real_data.sh --enrich --model claude-sonnet-5 --limit 20
set -e
cd "$(dirname "$0")" || exit 1

if ! command -v python3 >/dev/null 2>&1; then
  echo "Python 3 is required. See START-HERE.md."
  exit 1
fi

echo "Building the dashboard from real Claude Fable 5.2 Code activity..."
python3 build_real_data.py --mode sample "$@"

echo "Starting the dashboard..."
exec python3 server.py
