# Gerador de dados reais

## Função

`build_real_data.py` lê transcritos `.jsonl`, skills, agents, commands, plans e arquivos de memória do Claude Fable 5.2 Code. Gera `brain.json`, `panels.json` e `config.json` em `data/sample` ou `data/user`. Sessões viram nós `run`; projetos são agrupados em áreas/rotinas; prompts viram notas. Antes de gravar, anexa `brain['runs']` com rotinas, feed, hoje e ontem. A interface considera `data_mode=real` somente quando `brain.json` contém esse dicionário; uma importação pura permanece `local`, com painéis operacionais vazios.

O gerador aplica `scrub` ao texto de saída e de enriquecimento para remover segredos reconhecidos.

## Execução e opções

```sh
python3 build_real_data.py --mode sample
python3 build_real_data.py --source ~/.claude --mode user --tz America/Maceio
python3 build_real_data.py --mode user --enrich --model claude-sonnet-5 --limit 40
```

`--source` usa `~/.claude`; `--mode` aceita `sample` (padrão) ou `user`; `--tz` usa `$AI_OS_TZ` ou `America/Maceio`. `--out` substitui o diretório de saída. `--cache-dir` define o cache de enriquecimento (padrão `~/.cache/ai-os-dashboard/enrichment`); `--memory-map` define o destino MAPS (padrão `<saída>/maps`).

`--enrich` solicita resumos pela API Anthropic; sem credenciais, é ignorado silenciosamente. Para Avello Gateway, configure `ANTHROPIC_BASE_URL` e `ANTHROPIC_AUTH_TOKEN`. `--model` usa `claude-sonnet-5`; `--limit` limita sessões enriquecidas (40); `--max-sessions` limita transcritos lidos (400); `--max-bytes` ignora transcritos acima de 20 MB; `--timeout` define 90 s por requisição; `--retries` define 2 tentativas.

## MAPS e arquivos

O mapa MAPS contém `index.md` e `areas/*.md`. Valide caminhos, seções e ordem com:

```sh
python3 check_memory_map.py --map data/user/maps
```

Os JSON são gravados atomicamente (arquivo temporário seguido de substituição), mas substituem o destino de mesmo nome; não há mesclagem.

## Modo sample × modo user

`sample` grava em `data/sample`; `user` grava em `data/user`. Executar no modo `user` substitui o índice `data/user/brain.json` existente, inclusive dados importados (por exemplo, um índice de 2.000 nós). Faça a execução sabendo que o gerador não preserva nem mescla esse conteúdo.

`refresh_real_data.sh` sempre executa `build_real_data.py --mode sample`, encaminha os argumentos adicionais e inicia `python3 server.py`. Não use o wrapper para atualizar `data/user`. Para esse modo, execute o gerador e inicie o servidor separadamente:

```sh
python3 build_real_data.py --mode user
python3 server.py --user
```