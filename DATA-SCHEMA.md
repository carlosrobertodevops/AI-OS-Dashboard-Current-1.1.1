# Local data contract

The server reads `data/sample/{brain,panels,config}.json` by default. `import_files.py` builds `data/user/` from the folder you choose. It does not copy file contents. Launch imported data with `python3 server.py --user`.

`brain.json` has `generated` (ISO time), `areas` (string list), `counts` and `layers` (number maps), `nodes` and `links`. Each node has `id`, `label`, `kind`, `layer`, `area`, `path`, `note`, and `deg`; file nodes also have `day` (UTC modified date, `YYYY-MM-DD`) for Timeline. Each link has `s`, `t`, and `k`. `root` is the central node. Folder nodes use `kind: area`; imported text files use `kind: note`, `layer: memory`. `path` is relative to the selected folder, never an absolute path.

`panels.json` has `rendered`, `today`, `pulse`, `actions`, `plans`, and `mail`. Imported-file mode leaves operational metrics empty. `config.json` has gate dates, clocks and optional focus copy. The included sample files provide concrete, fictional examples.

The importer uses the first folder level as an area and files at the root as `uncategorized`. It follows no symlinks. Every open-text request must match an indexed relative path, remain under the selected root after path resolution, have a `.md` or `.txt` extension, decode as UTF-8, and be no larger than 256 KB. Re-run the importer after adding or moving files.

## Candidate import state

The default imported panels set `import_only: true`. The UI shows operational sources as unconnected. Remove this marker only when supplying your own operational snapshots. Generated user config sets `gate_configured: false`; set it to true only with your own gate dates. Reimport refreshes brain/source metadata while preserving existing user config and panel files.

## Real local activity (build_real_data.py)

`build_real_data.py` fills the same three files from the local Claude Fable 5.2 Code home instead of the fictional sample. It writes `brain.json`, `panels.json` and `config.json` only, so the package folder keeps its original file set.

| Source | Node | Layer |
| --- | --- | --- |
| Claude Fable 5.2 Code project directory | `kind: area` | `core` |
| Project sessions, grouped per project | `kind: routine` | `routines` |
| One session | `kind: run` | `runs` |
| User prompts of a session | `kind: note` | `memory` |
| `~/.claude/projects/*/memory/*.md` | `kind: memory` | `memory` |
| `~/.claude/skills/*/SKILL.md` | `kind: skill` | `skills` |
| `~/.claude/agents/*.md` | `kind: app` | `apps` |
| `~/.claude/commands/*.md` | `kind: host` | `apps` |
| `~/.claude/plans/*.md` | `kind: plan` | `memory` |

Links: `tree` root to area, `routine` area to routine, `run` routine to run, `reference` run to prompt, `file` area to memory or plan, `skill` and `app` root to catalogue node. A `run` node's parent is the source of its `k: run` link, which the UI uses to draw it under its routine; the Timeline view only lists runs whose parent is a routine.

`brain.json` also carries a `runs` object with `routines`, `feed`, `today`, `yesterday` and `registry_error`. The server reads it to fill the "Today's routines" panel; without it the panel falls back to the sample roster.

`config.json` gains `local_tz` and `local_tz_offset`. The server is authoritative for the timezone: it replaces `clocks[0]` with the workspace zone (`AI_OS_TZ`, default `America/Maceio`) and the front-end reads `local_tz` so the clock and the local day boundaries match the server.

Enrichment is opt-in. With `--enrich`, session labels and summaries come from the Anthropic Messages API at `ANTHROPIC_BASE_URL` (the Avello Gateway by default) using `ANTHROPIC_AUTH_TOKEN` from the environment. Credentials are never written to disk or to a command line, credential-shaped strings are stripped before anything is sent, and answers are cached by content hash under `~/.cache/ai-os-dashboard/enrichment` so a re-run does not re-bill the same session. Without the token the build falls back to the local title and prompt text.

## MAPS memory map

`--memory-map` writes a MAPS-style memory map: `index.md` under 60 lines holding one line per area, and one signpost per area under 80 lines with the six fixed sections in order (Projects, State, Skills, Memory, Routines, Not here). Each line is `- [name](absolute path): one-line note`. `check_memory_map.py` validates the map in one command and exits non-zero when a listed path moved, a section is missing or out of order, or a signpost is not reachable from the root map.
