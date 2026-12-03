# 05 — Desenvolvimento e manutenção

## Componentes do pacote

- `server.py` — servidor HTTP local, somente leitura, em `127.0.0.1`; porta padrão `18775`. Atende `GET /api/brain`, `/api/config`, `/api/panels`, `/api/file` e `/api/branding`, além de `index.html`, `/skins/*` e `/static/*`. Valida o grafo com `read_brain` antes de servir. `--user`, `--no-open` e `--port` controlam modo, abertura do navegador e porta. Valida `Host` e `Origin` contra DNS rebinding, permite navegação principal iniciada em outro site, bloqueia sub-recursos cross-origin e aplica CSP com hashes dos scripts inline.
- `import_files.py` — indexa até 2.000 arquivos `.md`/`.txt` UTF-8, de até 256 KB cada, sem copiar nem alterar originais; grava em `data/user/`.
- `setup.py` — valida integridade antes de iniciar. `--check-only` valida sem iniciar; `--workspace <pasta>` importa antes de iniciar. Também aceita `--user`, `--name` e `--no-open`.
- `refresh_real_data.sh` — executa sempre `build_real_data.py --mode sample`, encaminha argumentos adicionais e inicia `server.py`.
- `build_real_data.py` gera os dados do dashboard e o memory map; `check_memory_map.py --map <dir>` valida o mapa MAPS.
- `verify_package.py` verifica os arquivos listados no manifesto. `source/` contém a UI editável; `source/rebuild.py` regenera `index.html`. Edite `source/`, nunca `index.html`.
- Os auxiliares de limpeza manual e revisão prévia para Windows e macOS ficam em `extras/clean-up-{windows,macos}/` e `downloads/clean-up-{windows,macos}.zip`. O servidor distribui os ZIPs; a interface não promete ganho de velocidade nem executa exclusão de arquivos ou limpeza do registro.

## Integridade do pacote

`SHA256SUMS.txt` contém 443 linhas no formato `<sha256-hex>  <caminho-relativo>`, compatível com `sha256sum`. `setup.py` exige igualdade exata entre o conjunto de arquivos encontrados e o manifesto antes de comparar hashes; arquivo extra, ausente, divergente ou link simbólico falha. Exclui, por nome de diretório: `.git`, `.delta`, `.claude`, `.codegraph`, `__pycache__`, `node_modules`, `.venv`, `venv`, `.idea`, `.vscode`, `.pytest_cache`, `.mypy_cache`, `.ruff_cache`, `.cache`, `dist`, `build` e `.DS_Store`; também `data/user/`, `data/sample/maps/`, `docs/` e os arquivos `AGENTS.md` e `CLAUDE.md` na raiz do pacote. As exclusões de conteúdo exclusivo do repositório são ancoradas na raiz; outros arquivos `CLAUDE.md` permanecem cobertos.

`verify_package.py` é uma política diferente: valida cada arquivo listado, mas não detecta arquivos extras. Não há gerador do manifesto no repositório. Para regenerá-lo, aplique as mesmas exclusões, calcule SHA-256, ordene caminhos lexicograficamente e grave UTF-8/LF como `<digest>  <caminho>\n`.

## Construção da interface

Altere os arquivos-fonte em `source/` e execute `python3 source/rebuild.py` para gerar `index.html`; o script não altera dados nem configuração do servidor.

## Atualização e validação

Na raiz do pacote:

```sh
python3 build_real_data.py --mode sample
./refresh_real_data.sh
python3 setup.py --check-only
python3 verify_package.py
python3 check_memory_map.py --map data/user/maps
```

O fluxo de workspace do usuário substitui o grafo importado ao gerar os dados:

```sh
python3 build_real_data.py --source ~/.claude --mode user --tz America/Maceio
python3 server.py --user
```

## Rollback

Antes de substituir uma versão ou regenerar artefatos, mantenha a pasta anterior e o ZIP correspondente. Em caso de falha, restaure a cópia preservada; não sobrescreva o único pacote funcional.
