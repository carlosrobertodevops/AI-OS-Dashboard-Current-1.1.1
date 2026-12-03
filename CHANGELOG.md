# Current dashboard changelog

## 1.1.1, 15 October 2026

Changes since the published Current 1.0.4 package. Classic remains a separate design.

### Layout

- Move supporting sections, including Today, between the left column, right column, below-graph area and bottom panels. Visible grips, a reserved drop position and a grip destination menu help place them.
- Collapse sections, resize their text area and use Show all for clipped content. Preferences persist in this browser at the same address. Reset restores the supplied layout without changing dashboard files.
- Compact Arrange and Adjust design controls share the subtitle row. Settings reserve space on desktop and appear inline on narrow screens.
- Focus starts collapsed at the very top. Expand it or turn Show focus strip off in Adjust design > Layout.
- Desktop and phone graph height use the matching breakpoint. Graph scrolling allows ordinary page scrolling; Ctrl/Cmd + wheel zooms the map.

### Manual tools and setup

- The Skills deck opens included Clean up, Import & refresh and Backup & update guides. Buttons do not execute shell commands.
- Optional Cleanup tools are included for macOS and Windows. Preview first. Windows apply requires exact selected process tokens plus confirmation. No file deletion, elevation, security-policy bypass or automatic scheduling is included.
- The update helper previews/copies compatible user JSON into a fresh extraction. Original notes and the previous folder remain unchanged for rollback. Existing config and panels survive refresh imports.
- Setup, import, reopen, update and rollback commands were checked on macOS and a Windows x64 VM. Python 3.11+ with current security updates is required. No additional dashboard Python packages, API key or AI subscription is needed for the sample.

### Security

- Archive allowlists, secret markers, reviewed sample/static hashes and manifests are checked before release. Every new release needs a fresh security review of the exact ZIP.
- Loopback Host/Origin checks, hashed script CSP, frame blocking, escaped imported metadata, bounded JSON and linked-path refusal harden the local read-only server.
- More resilient asset loading during rapid reloads, with a larger local connection queue and safe graph colors while theme CSS is unavailable.
- Mac Cleanup refuses root, checks current-user ownership and removes the former sudo/purge/eval paths. Windows checks user/session/creation identity and preserves read-only ownership checks in WhatIf mode.
- See SECURITY.md for scope, runtime requirements and remaining limitations. No absolute security guarantee is made.

## 1.0.4

Previous published Current package. Keep its original ZIP/folder if you need rollback. Internal review and RC builds are not separate member releases.
