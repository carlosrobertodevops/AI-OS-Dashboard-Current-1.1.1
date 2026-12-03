---
name: ai-os-clean-up-macos
description: Inspect macOS memory and review orphaned browser automation processes with the bundled health and cleanup scripts. Use for manual AI OS maintenance on a Mac.
---

Resolve scripts relative to this skill folder. This tool does not need an AI API, a dashboard runner or a scheduler.

Run `bash scripts/health.sh` for the read-only report and `bash scripts/sweep.sh` to preview candidates. Process output can contain private paths or command arguments; summarize rather than sharing raw logs.

Candidates are browser automation processes whose parent is PID 1. An orphan can still be useful. Review the list with the user before `bash scripts/sweep.sh --apply`; do not infer permission to stop processes from permission to inspect memory. There is no file deletion. No sudo rules or schedule are installed.

Never run as root or request sudo. The script limits candidates to the current user and checks ownership again before stopping. It has no purge operation.

Apply mode sends TERM and may escalate to KILL. The script rechecks candidate identity before signalling. Do not run apply while an automation or rendering job in the list is still needed.

The scripts require macOS. High swap alone is not evidence that cleanup or a restart is needed. Do not promise speed improvements or a particular amount of memory reclaimed. Read START-HERE.md for manual operation and limits.
