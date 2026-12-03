# Local data contract

The server reads `data/sample/{brain,panels,config}.json` by default. `import_files.py` builds `data/user/` from the folder you choose. It does not copy file contents. Launch imported data with `python3 server.py --user`.

`brain.json` has `generated` (ISO time), `areas` (string list), `counts` and `layers` (number maps), `nodes` and `links`. Each node has `id`, `label`, `kind`, `layer`, `area`, `path`, `note`, and `deg`; file nodes also have `day` (UTC modified date, `YYYY-MM-DD`) for Timeline. Each link has `s`, `t`, and `k`. `root` is the central node. Folder nodes use `kind: area`; imported text files use `kind: note`, `layer: memory`. `path` is relative to the selected folder, never an absolute path.

`panels.json` has `rendered`, `today`, `pulse`, `actions`, `plans`, and `mail`. Imported-file mode leaves operational metrics empty. `config.json` has gate dates, clocks and optional focus copy. The included sample files provide concrete, fictional examples.

The importer uses the first folder level as an area and files at the root as `uncategorized`. It follows no symlinks. Every open-text request must match an indexed relative path, remain under the selected root after path resolution, have a `.md` or `.txt` extension, decode as UTF-8, and be no larger than 256 KB. Re-run the importer after adding or moving files.

## Candidate import state

The default imported panels set `import_only: true`. The UI shows operational sources as unconnected. Remove this marker only when supplying your own operational snapshots. Generated user config sets `gate_configured: false`; set it to true only with your own gate dates. Reimport refreshes brain/source metadata while preserving existing user config and panel files.
