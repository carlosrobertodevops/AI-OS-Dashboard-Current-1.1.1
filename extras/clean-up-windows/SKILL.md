---
name: ai-os-clean-up-windows
description: Inspect Windows memory and review detached browser automation with the bundled PowerShell helpers. Use for manual AI OS maintenance on Windows, not file or registry cleaning.
---

Resolve scripts relative to this folder. Read START-HERE.md for commands and platform limits. Do not run on macOS/Linux or ask for Administrator rights.

Run `.\scripts\health.ps1` for a read-only memory report and `.\scripts\sweep.ps1` for preview. Explain that a missing parent is a heuristic: a detached automation can still be useful. The selector requires the current user's SID/session, a known browser-automation executable and a creation time older than one minute. Ordinary browser windows and unknown ownership are excluded. Do not infer permission to stop from permission to inspect.

Obtain the user's approval for specific candidates. Apply only the approved preview tokens with `.\scripts\sweep.ps1 -Apply -Token 'PID:hash'`. Native confirmation remains enabled. Never use `-Confirm:$false` unless the user explicitly requests skipping that prompt after approving those exact candidates. Preview again if a token changes. Stop functions are never reachable from the dashboard browser.

Do not change execution policy, unblock files, elevate, disable Defender/firewall, delete files or add startup/scheduled tasks. If Windows blocks an unsigned downloaded script, explain the policy restriction and use Task Manager for manual inspection instead. No internet, API key, logging or paid model is required. No speed improvement is guaranteed.
