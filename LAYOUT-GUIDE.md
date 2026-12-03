# Current 1.1.1 layout guide

Current 1.1.1 is the configurable local dashboard package. The package version is separate from the Classic/Current design choice.

## First result

1. Extract into a new folder. Run `python3 setup.py --check-only` then `python3 setup.py`. Use a currently patched Python 3.11+; older runtimes are refused. The sample opens at `http://127.0.0.1:18775/`. Stop with Ctrl+C.
2. Focus is the small collapsed row at the very top. Click it to expand. Adjust design > Layout > Show focus strip enables or disables the entire row. Click Arrange under the dashboard title to move panels. Drag a dotted grip into the left column, right column, below the graph or bottom panels. The orange placeholder reserves the destination. Release to place the section. Today is movable with the other sections. The graph remains the fixed anchor.
3. Click a grip instead to choose a destination or Move up / Move down with the keyboard. Escape closes that menu or cancels an active drag. Click Done to finish.
4. Drag a section's lower handle to change visible content height. Arrow Up / Down adjusts by 30 pixels, Home selects 60 and End shows all content. Scroll shortened content or use Show all to reach every item. Column and graph handles retain their keyboard controls on desktop.
5. Open Adjust design in that same compact subtitle line. The existing typography, column, graph, spacing and map sliders remain available. Groups collapse. Phone graph height is enabled at 760 px or narrower; the desktop/tablet graph height control is enabled above 760 px. Their hints explain the breakpoint. Entering graph full screen closes settings. Minimize with × or Escape. Desktop reserves room for the settings dock. At narrower widths the panel sits above the dashboard in normal page flow.
6. Move two sections, resize one, change a slider then reload. The layout should remain. Reset layout restores the supplied baseline. It changes browser preferences only.

## Saving and restart

Focus starts collapsed at the top. Expansion and visibility both persist. Reset restores it to visible and collapsed.

Changes save automatically in this browser at this address. They do not sync between devices or browsers. Keep the same hostname and port when restarting. Changing `127.0.0.1` to `localhost` also changes browser storage. Export settings downloads a JSON backup without dashboard content. This package has no settings-import UI. Keep the browser profile and original origin to retain the layout.

The server uses a fixed default port so normal restarts keep the same origin. If it is busy, stop your previous copy or run `python3 server.py --port 18776` consistently. A new port starts a separate layout.

## Your files and upgrade

Use `python3 setup.py --workspace "/path/to/your/notes"` only after the sample works. Import reads UTF-8 `.md` and `.txt`, at most 2,000 files and 256 KiB per file. It builds folder/file graph relationships. It does not infer semantic links or connect operational panels. Unconnected panels are empty or unavailable. Sample panels are fictional.

Keep the old extracted folder and ZIP. Extract this package alongside it, never over it. In the new folder, run `python3 setup.py --check-only`. Preview the user-data copy with `python3 update_from.py "/path/to/previous/dashboard"`. After reviewing the file list, repeat with `--apply` then launch `python3 setup.py --user`. The helper copies supported user JSON, including custom config, panels and branding. It refuses a nonempty new user folder. Original notes and the old package remain unchanged. If there is no previous imported graph, import notes directly instead. See the Backup & update card for the complete offline guide.

To roll back, stop this server and launch the old folder normally. Layout preferences use a separate versioned key and do not overwrite 1.0.4 preferences. Custom code and integrations need manual comparison; the helper never copies old executable code.

Reset never deletes files, imports, notes or tasks. No runner, voice or chat integration is included. Routines are hidden by default and remain unconnected. No credentials or paid provider are needed.

## Included manual tools

The Skills deck has three working guide buttons: Clean up, Import & refresh and Backup & update. These open local instructions rather than running shell commands. Clean up includes optional skills/scripts in `extras/clean-up-macos/` and `extras/clean-up-windows/`. The guide has separate commands for each OS. Preview before stopping anything. Windows apply requires exact selected preview tokens plus confirmation. Both variants restrict candidates to the current user and recheck identity. Neither deletes files, installs a scheduler or promises a speed improvement. No sudo/purge or security-policy bypass is included. Linux Cleanup is not supplied. The old Weekly review, Organize notes and Draft outline examples were removed because this package had no executor for them.

Read SECURITY.md before sharing an extracted folder. Imported `data/user` stays private. Release archives are screened against reviewed fictional fixture hashes; any changed archive needs a new security check. Windows native PowerShell 5.1/CIM, preview, WhatIf and controlled stopping were checked under a standard user in an x64 VM. Only disposable test automation was stopped. Unsigned-script policies can still block Cleanup; use Task Manager instead of bypassing those protections.

## Editing and limits

Editable modules are in `source/`. `python3 source/rebuild.py` rebuilds HTML without touching data. After intentional edits the original checksums no longer match. Preserve a clean ZIP and use direct `server.py` launch only for source you have reviewed.

macOS, Chromium, native Safari and Windows x64 VM checks are recorded in the release review. Windows extraction/setup/import/update/rollback use the documented commands. Windows ARM, Linux execution and physical touch devices have not been verified. Responsive viewport checks do not establish physical-phone support. Mobile layout has one readable column with the same zone/order model; the grip menu is the alternative to touch drag. This package does not publish a server or provide remote/mobile access.
