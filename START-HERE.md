# AI OS Dashboard: start here

Open START-HERE.html for a readable offline copy of this guide. It does not start the dashboard.

## Pick a design, then see the sample

Builder includes V1 / Classic (the orange layout shown in the MAPS video) and V2 / Current (a newer layout with optional priorities and resize controls). Choose one ZIP to start. `1.1.1` is the package version, not the design number. The two designs can live in separate folders.

This is an editable local dashboard with fictional sample data. It is not a copy of a connected personal AI OS. Voice, automation, sync, email and calendar connections are unavailable. Routine controls do not run jobs. You need Python 3.11 or newer and a browser. No API key or AI subscription is needed to view the sample. Local agent help may require the agent's own account. Setup, import, update and rollback were tested on macOS and a Windows x64 VM. Linux commands are provided but remain unverified.

## Use a local coding agent, if you have one

Open Claude Code on your computer. Paste the full prompt in INSTALL-WITH-AGENT.md and replace its placeholder with the path to your downloaded ZIP or extracted dashboard folder. A local agent can access that path when you grant it access. A remote web chat cannot access your computer from a pasted path. The agent should extract a ZIP to a new folder, verify every included checksum, launch the included UI and report the local address. It should ask before importing any folder of your own files. This is guided setup, not one-click installation; installing Python or the coding agent may still be a manual step.

## Manual setup

1. Download one ZIP. Extract it with your normal file manager, keeping the entire `AI-OS-Dashboard-...-1.1.1` folder together. Never run `index.html` directly.
2. Open a terminal in that extracted folder. Check Python with the command for your system below. It must report 3.11 or newer. If Python is absent, install it from [python.org](https://www.python.org/downloads/) and reopen the terminal. No admin changes are made by this package.
3. Run the verification command, then the launch command. Verification must say `Package verified`. The launcher opens a browser or prints a `http://127.0.0.1:.../` address that you can open yourself. Keep the terminal open. Stop with Ctrl+C.

| System             | Open terminal in folder                                                                            | Check Python        | Verify                          | Launch             |
| ------------------ | -------------------------------------------------------------------------------------------------- | ------------------- | ------------------------------- | ------------------ |
| Windows PowerShell | In File Explorer, open the extracted folder, click the address bar, type `powershell`, press Enter | `py -3 --version`   | `py -3 setup.py --check-only`   | `py -3 setup.py`   |
| macOS Terminal     | Type `cd `, drag the extracted folder from Finder into Terminal, press Return                      | `python3 --version` | `python3 setup.py --check-only` | `python3 setup.py` |
| Linux terminal     | Type `cd ` followed by the quoted path to the extracted folder                                     | `python3 --version` | `python3 setup.py --check-only` | `python3 setup.py` |

On Windows, if `py -3` is unavailable but `python --version` reports Python 3.11+, use `python` instead of `py -3` in both commands. On Linux or macOS, if `python3` is unavailable but `python --version` reports 3.11+, use `python` instead. In PowerShell, a path with spaces can be entered as `cd 'C:\Users\you\Downloads\AI-OS-Dashboard-Current-1.1.1'`. Do not disable operating-system security features to run `start.command`; the terminal steps are the supported route.

The heading says AI OS by default. To use your own name, run `python3 setup.py --name "Alex OS"` on macOS/Linux or `py -3 setup.py --name "Alex OS"` on Windows PowerShell. This saves the name locally and starts the dashboard; later launches keep it. Run with `--name "AI OS"` to restore the default. Naming is optional.

Try the six graph views, search for a sample file, click its card and open its text. The graph and sample panels should load. If the browser does not open, copy the printed local URL. To restart later, run the same launch command in this folder.

## From free MAPS to this dashboard

The [free MAPS guide](https://github.com/pavrus117/ai-os-maps-guide) explains the method. This paid package supplies a ready-made screen that you can launch first. You do not need to build a VPS or routines just to see it.

- **Already have a MAPS folder?** After the sample works, explicitly choose that folder for import. In the same terminal run `python3 setup.py --workspace "/path/to/your/MAPS folder"` on macOS/Linux, or `py -3 setup.py --workspace 'C:\path\to\your\MAPS folder'` in PowerShell. The importer only indexes eligible text files; it does not change them. Keep the package private because `data/user/source.json` records the chosen path.
- **Starting fresh?** Begin with the free guide's Card 0 interview and Card 1 Memory. Put your own notes in one folder, then import that folder using the command above when ready. Keep that folder as your source of truth.
- **Already imported?** Run `python3 setup.py --user` or `py -3 setup.py --user` to open the same index. Reimport your chosen folder when its files change.

Do not apply the free guide's Card 4 and Card 5 build instructions to this package. Those cards ask an agent to create a screen and brain views from scratch, which can overwrite the included interface. Use this package's existing UI. The importer reads up to 2,000 UTF-8 `.md` and `.txt` files of at most 256 KB each, assigns areas from top-level folders and links folders to files. It does not interpret MAPS signposts, infer semantic relationships, wire routines or populate live operational panels. Imported mode has a file graph and empty/unavailable live panels. DATA-SCHEMA.md documents customization data; any richer MAPS adapter is separate work.

If you intentionally edit the included source, `setup.py` will correctly report a checksum mismatch. After you understand and trust your own changes, launch directly from the extracted folder with `python3 server.py` (macOS/Linux) or `py -3 server.py` (Windows PowerShell). Add `--user` to either command to view a previously imported folder. Direct launch skips package verification; keep the original ZIP if you want a clean reference copy.

## Help and terms

See TROUBLESHOOTING.md. Builder members can post package setup questions on the download post, including design, version, operating system, Python version, browser and exact error. Remove private file names and text from screenshots. Never post keys or passwords. There is no guaranteed reply time or custom integration included. See USAGE.md for continued use after cancellation and source permissions.

## Security and privacy

Read SECURITY.md. Use a currently patched Python 3.11+. Do not share an extracted folder after importing private files. No remote-access server or browser shell endpoint is included.

## Current layout and tools

Focus starts collapsed at the very top. Adjust design > Layout > Show focus strip enables or disables it. The Skills deck opens included offline Cleanup (Mac / Windows), Import & refresh and Backup & update workflows. Browser buttons do not execute shell commands.

## Updating an existing package

Keep the old extracted folder and ZIP. Extract this ZIP into a new folder. In the new folder run `python3 setup.py --check-only`, then `python3 update_from.py "/path/to/previous/dashboard"` to preview. Repeat with `--apply` to copy compatible user JSON, then `python3 setup.py --user`. On Windows use `py -3`. The helper preserves the old package and refuses existing new user data. Custom executable code and integrations need manual comparison. Stop the new server and launch the old folder to roll back.

Read LAYOUT-GUIDE.md for Arrange, settings and limitations. Use the version and checksum from your trusted download post. Keep the original clean ZIP for future setup.
