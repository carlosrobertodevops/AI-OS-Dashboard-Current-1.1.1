# Troubleshooting

| Symptom | Check |
| --- | --- |
| Python command missing | Check `py -3 --version` on Windows or `python3 --version` on macOS/Linux. If unavailable, try `python --version`. Install Python 3.11+ from python.org if needed. |
| `Package verification failed` | If you did not edit the package, keep the entire folder together and extract a fresh copy of the original ZIP into a new folder. Normal `.DS_Store` and Python bytecode caches are ignored. Intentional source edits change checksums; see the direct server command in START-HERE.md. |
| Browser did not open | Copy the printed `127.0.0.1` URL into your browser. Keep Terminal open. |
| Another app uses the port | The default launcher chooses a free local port. If using `--port`, omit it and retry. |
| No graph | Refresh once. Check that `data/sample/brain.json` exists. If using `--user`, rerun the importer. |
| A file does not open | Only indexed UTF-8 `.md` and `.txt` files of at most 256 KB can open. Symlinks and files outside the selected folder are refused. Reimport after changing files. |
| Panels say no data | This edition has no live pipeline. Imported files populate the graph only; operational panels remain empty or sample-labelled. MAPS signposts are not interpreted as semantic links. |
| Run or voice control unavailable | These integrations are deliberately absent. No request was queued or sent. |
| Layout looks odd | Use the fit control and the reset layout button. Browser localStorage stores layout preferences. |

The local server reads from the extracted package and, only after explicit import, from the selected source folder. It has no write or command execution HTTP routes and makes no outbound requests.
