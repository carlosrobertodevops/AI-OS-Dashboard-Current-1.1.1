# Prompt for a local coding agent

Paste everything below into Claude Code or Codex running on your own computer. Replace the bracketed path first. Give the agent file access when prompted. This prompt does not work in a remote chat that cannot read your files.

```text
I downloaded the AI OS Dashboard package. My ZIP or extracted dashboard folder is:
[PASTE THE FULL LOCAL ZIP OR FOLDER PATH HERE]

Please help me launch the included dashboard using only local, reversible steps. Detect my operating system and find a Python 3.11+ command (Windows: py -3 or python; macOS/Linux: python3 or python). If Python is missing, give me the official python.org installation instructions and pause for me to complete them. Do not install software, change system settings, use admin privileges, run paid calls or connect remote services.

If I supplied a ZIP, inspect its entries before extraction. Reject absolute paths, parent traversal, symlinks and names outside one expected AI-OS-Dashboard-...-1.1.1 top folder. Extract into a new folder that does not overwrite existing files. If I supplied an extracted folder, work in that folder. Read START-HERE.md. Run the included setup.py --check-only with the detected Python command. If verification fails, stop and report the exact error rather than modifying package files. Do not rebuild, redesign or recreate the included UI.

After verification, run the included setup.py with that Python command. Open or tell me the printed 127.0.0.1 URL. Confirm the fictional sample loads, the six view controls respond, and a sample text file opens. Keep the server local and tell me how to stop it. Do not use a public bind address.

Use the default AI OS title. Only if I explicitly request a personal title, run setup.py --name with the exact name I choose, for example Alex OS. Do not inspect or import any of my own workspace files unless I explicitly choose a folder. If I do choose one, run setup.py --workspace with exactly that path, report the number of files indexed, and explain what remains sample or unavailable. Never apply the free MAPS guide's Card 4 or Card 5 build steps to this package. Do not add API keys, automation, voice, sync, email or calendar integrations.
```
