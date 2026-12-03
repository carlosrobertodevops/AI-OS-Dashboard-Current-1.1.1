# Contrato de dados — AI OS Dashboard 1.1.1

## Visão geral

O servidor lê `data/sample/{brain,panels,config}.json` por padrão. Esse é o modo `sample`. O modo usuário lê `data/user/*`, preparado por `setup.py --workspace` ou `import_files.py`. A API informa `data_mode`: `sample`, `local` ou `real`.

## brain.json

Chaves de topo: `generated`, `areas`, `counts`, `layers`, `nodes`, `links`; `runs` é opcional.

```json
{
  "generated": "2026-12-03T18:07:23+00:00",
  "areas": [], "counts": {}, "layers": {},
  "nodes": [], "links": [],
  "runs": {
    "routines": [], "feed": [], "today": {}, "yesterday": {}
  }
}
```

O servidor exige `areas`, `nodes` e `links` como listas, além de um nó `id: "root"`. Limites: 2.000 áreas, 5.000 nós, 20.000 links e 16 MB por arquivo JSON.

### Node

Chaves: `id`, `label`, `kind`, `layer`, `area`, `path`, `note`, `deg`. Campos opcionais por tipo: `day`, `model`, `host`, `schedule`, `event`, `effort`, `cost`, `cost_30d`, `runs_n`, `fail_n`, `missed_n`, `secs`, `status`, `last_status`, `ts`, `last_ts`.

### Link

Chaves: `s` (origem), `t` (destino), `k` (tipo). Valores de `k`: `tree`, `routine`, `skill`, `app`, `run`, `reference`.

### runs

`build_real_data.py` inclui `runs` no `brain.json` gerado. A estrutura contém `routines[]`, `feed[]`, `today`, `yesterday` e, opcionalmente, `registry_error`. A API `/api/panels` obtém as execuções desse objeto. Sem ele, retorna listas vazias e mantém `data_mode` como `sample` ou `local`. Com `runs` como objeto, define `data_mode` como `real`.

## panels.json

Seções: `rendered`, `today`, `pulse`, `actions`, `plans`, `mail`. Arquivos de importação também têm `import_only: true`; nessas condições, as seções operacionais ficam vazias. A API deriva os dados de execução de `brain.json`, não de uma seção de `panels.json`.

## config.json

Chaves: `gate_start`, `gate_end`, `review`, `target`, `clocks` (`[[label, tz], ...]`), `focus` (`primary`, `secondary`, `next`, `waiting`, `note`, `progress_label`, `progress_detail`, `prep_heading`, `wait_heading`, `duration`, `views`, `completed[]`, `start`, `updated`), `local_tz`, `local_tz_offset`, `gate_configured`, `created`.

O servidor define `clocks[0]` como `['Local', <IANA>]`, com `AI_OS_TZ` ou `America/Maceio`. A API `/api/config` expõe `local_tz` e `local_tz_offset`. O cliente usa `local_tz` em `window.LOCAL_TZ` para alinhar relógio e limites do dia local.

## MAPS memory map

`build_real_data.py --memory-map` gera o mapa em `<saida>/maps` por padrão. `maps/index.md` tem menos de 60 linhas e uma linha por área. `maps/areas/<area>.md` tem menos de 80 linhas e seções fixas: Projects, State, Skills, Memory, Routines, Not here. Valide com:

```sh
python3 check_memory_map.py --map <dir>
```

`data/sample/maps/` não faz parte do manifesto do pacote. O diretório contém dados gerados.

## Importação

`import_files.py` indexa até 2.000 arquivos `.md` ou `.txt` em UTF-8, com até 256 KB cada. As áreas correspondem ao primeiro nível de pasta. O comando grava `data/user/{brain,config,panels,source}.json` e não cria `runs`.
