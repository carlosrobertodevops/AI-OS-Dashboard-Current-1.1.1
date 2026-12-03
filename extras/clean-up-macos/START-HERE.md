# Clean up for macOS

A manual adaptation of the AI OS health and orphaned-automation cleanup scripts. No API key, runner or paid model is required. It does not delete files or close ordinary browser windows.

Open Terminal in this folder and run:

```sh
bash scripts/health.sh
bash scripts/sweep.sh
```

The first command reports memory and app usage. The second previews candidates without stopping anything or writing an action log. Candidates are orphaned headless browser, webdriver or Playwright/Puppeteer processes whose parent is PID 1. This is a heuristic. A detached automation can still be useful.

Read the complete list. When you want to stop those candidates, run:

```sh
bash scripts/sweep.sh --apply
```

Apply rechecks the candidate's identity, sends TERM then may use KILL. Avoid apply while a listed automation/render is needed. Logs go to `~/Library/Logs/ai-os-clean-up/`; review them before sharing because they can contain paths and process arguments.

Run as your ordinary user without sudo. Only that user's candidates are selected and ownership is rechecked before stopping. No purge operation or privileged helper is included.

macOS only. Some report fields are specific to Apple Silicon and tracked development apps. Unknown metrics or a high swap reading do not prove a problem. No daily job is installed. All release QA uses mocked process/kill commands; no real process cleanup was run during package preparation.

For agent-assisted use, ask the local agent to read the included SKILL.md. Optional project installation: copy this entire folder to `.agents/skills/ai-os-clean-up-macos/` for Codex or `.claude/skills/ai-os-clean-up-macos/` for Claude Code. This is optional; the Terminal commands work directly from the extracted folder.
