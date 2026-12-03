# Contrato de dados — AI OS Dashboard 1.1.1

## Visão geral

O servidor lê `data/sample/{brain,panels,config}.json` por padrão (modo amostra) ou `data/user/*` após importação (`python3 setup.py --workspace <pasta>`, modo usuário).

## brain.json

Estrutura:

```json
{
  "generated": "2026-12-03T18:07:23.020466+00:00",
  "areas": ["sessions", "carlosroberto", "prod", ...],
  "counts": { "root":1, "area":14, "skill":115, ... },
  "layers": { "core":15, "memory":242, "skills":115, "routines":7, "apps":33, "runs":64 },
  "nodes": [ ... ],
  "links": [ ... ],
  "runs": { "routines": [ ... ], "feed": [ ... ], "today": { ... }, "yesterday": { ... } }
}
```

### Node

Chaves: `id`, `label`, `kind`, `layer`, `area`, `path`, `note`, `deg` (grau não direcionado). Opcionais conforme kind: `day` (YYYY-MM-DD), `model`, `host`, `schedule`, `event`, `effort`, `cost`, `cost_30d`, `runs_n`, `fail_n`, `missed_n`, `secs`, `status`, `last_status`, `ts`, `last_ts`.

Kinds: `root` (1), `area`, `project`, `state`, `skill`, `memory`, `note`, `handoff`, `spec`, `plan`, `research`, `dash`, `script`, `vault`, `routine`, `hook`, `app`, `host`, `run`.

Layers: `core` (root/area), `memory`, `skills`, `routines`, `apps`, `runs`.

### Link

Chaves: `s` (source), `t` (target), `k` (tipo).

Valores de `k`: `tree` (hierarquia root→área→artefato), `routine` (área→rotina), `skill` (área→skill), `app` (root→app), `run` (rotina→execução), `reference` (artefato→artefato).

### runs (embutido em brain.json)

`routines[]`: cada rotina com `name`, `enabled`, `manual_trigger`, `state`, `host`, `model`, `effort`, `manual`, `fired_today`, `next_fire`, `last` ({status, cost, head, ts, secs}).

`feed[]`: últimas execuções com `name`, `status`, `head`, `kind`, `ts`, `secs`, `cost`.

`today` / `yesterday`: `{error, ok, cost}`.

## panels.json

Seções: `rendered`, `today`, `pulse`, `actions`, `plans`, `mail`.

- `today`: `{date, plan[], tracker[]}`.
- `pulse`: `{week_from, quotas: {k:[actual,target|null]}, counters:{...}, quotas_line, last_row:{date,note}}`.
- `actions`: `{overdue[], due[], count_overdue, count_due, lanes:{}}`.
- `plans`: `{from, to, days:[{date, items:[{kind,text}]}]}`.
- `mail`: `{mail, calendar, scanned, status}`.

## config.json

Chaves: `gate_start`, `gate_end`, `review` (YYYY-MM-DD), `target`, `clocks` ([[label, tz], ...]), `focus` ({primary, secondary, next, waiting, note, progress_label, progress_detail, prep_heading, wait_heading, duration, views, completed[], start, updated}), `local_tz`, `local_tz_offset`, `gate_configured`, `created`.

O servidor injeta `clocks[0] = ["Local", <IANA>]` com o fuso do workspace (`AI_OS_TZ`, padrão America/Maceio) e expoe `local_tz` / `local_tz_offset`.

## MAPS memory map

Gerado por `build_real_data.py --memory-map`:

- `maps/index.md`: mapa-raiz (<60 linhas), uma linha por área, sem fatos.
- `maps/areas/<area>.md`: signpost por área (<80 linhas), seções fixas: Projects, State, Skills, Memory, Routines, Not here.

Verificador: `check_memory_map.py` (confirma caminhos, seções e ordem).

## Importação

`import_files.py` indexa até 2.000 arquivos UTF-8 `.md`/`.txt` (≤256 KB cada) de uma pasta escolhida, sem alterá-los. Áreas = primeiro nível de pasta. Gera `data/user/{brain,config,panels,source}.json`.
