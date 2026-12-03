# Gerador de dados reais

## Função

`build_real_data.py` lê `~/.claude` — transcritos `.jsonl`, skills, agents, commands, plans e memory — e gera `brain.json`, `panels.json` e `config.json` em `data/sample` ou `data/user`. Sessões tornam-se nós `run`; projetos são agrupados em áreas/rotinas; prompts tornam-se notas. O gerador remove segredos reconhecidos por `scrub` antes de usar texto na saída e no enriquecimento.

## Execução e opções

```sh
python3 build_real_data.py --source ~/.claude --mode user --tz America/Maceio
python3 build_real_data.py --source ~/.claude --mode user --enrich --model claude-sonnet-5 --limit 40 --max-sessions 400
python3 check_memory_map.py --map data/user/maps
```

`--source` define a origem; `--mode` aceita `sample` ou `user`; `--tz` usa fuso IANA. `--enrich` habilita resumos via API Anthropic; `--model` escolhe o modelo; `--limit` limita sessões enriquecidas; `--max-sessions` limita transcritos lidos. Sem credencial, o enriquecimento é ignorado. Configure `ANTHROPIC_BASE_URL` e `ANTHROPIC_AUTH_TOKEN` para Avello Gateway. O cache de enriquecimento fica em `~/.cache/ai-os-dashboard/enrichment`.

## MAPS e arquivos

`--memory-map` escolhe o destino opcional do mapa; por padrão, fica em `<saída>/maps`. O gerador cria `index.md` e `areas/*.md`, com referências a sessões e memória por área. `check_memory_map.py` valida o mapa.

Arquivos relevantes no pacote: `build_real_data.py`, `check_memory_map.py`, `data/user/brain.json`, `data/user/panels.json` e `data/user/config.json`.

Uma execução de referência produziu 64 sessões, 727 nós e 14 áreas; esses totais variam conforme os dados de origem.