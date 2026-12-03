# Clean up for Windows

Manual memory inspection and review of detached browser automation. Requires Windows with PowerShell 5.1+ and local CIM/WMI access. No Administrator rights, downloads, AI API or installation are needed. Scripts do not remove files, clean the registry, change security settings or install a service.

Open PowerShell in this folder. Inspect and preview:

```powershell
.\scripts\health.ps1
.\scripts\sweep.ps1
```

Preview stops nothing and writes no logs. Candidates must belong to your current user/session, match a specific automation executable, have a known creation time older than a minute and have no original parent still running. A detached job can still be useful. Review each candidate before continuing. Preview prints PID, name, memory, category and an identity token. It hides command arguments and private paths.

To stop one selected candidate, copy its entire Token value and replace the example:

```powershell
.\scripts\sweep.ps1 -Apply -Token '1234:REPLACE_WITH_THE_64_CHARACTER_HASH_FROM_PREVIEW'
```

An invalid example token is rejected. The command asks for confirmation. Use comma-separated quoted tokens for several selected candidates. `-WhatIf` previews the selected action without stopping. Identity, creation time and ownership are checked again after confirmation. Access denied, missing ownership or a changed process causes a skip. Stopping a needed automation can lose that job's unsaved work. This is process termination, not a general RAM optimizer.

If PowerShell blocks the downloaded unsigned scripts, do not lower execution policy, run an execution-policy bypass, unblock them automatically or disable protection. Check Task Manager manually or ask your administrator how to review scripts under your existing policy. Restrictive policies can prevent using this optional tool. The dashboard works without Cleanup.

Optional agent use: ask your local Codex or Claude Code agent to read this folder's SKILL.md. It must preview and ask before stopping. No scheduler or automatic startup is installed. Health readings alone do not prove that cleanup or restarting is needed.

Validation includes a Windows x64 VM with native PowerShell 5.1/CIM under a standard user: health, preview, WhatIf, stale-token refusal and controlled termination of a disposable headless browser. An ordinary browser and package files remained unchanged. Additional parser/mocked tests run on macOS. No real user job was stopped. This does not certify every Windows configuration. Download markings and organisation policies can block unsigned scripts; use the fallback above instead of weakening those protections.
