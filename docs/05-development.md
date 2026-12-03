# 05 — Desenvolvimento e manutenção

## Componentes do pacote

- `server.py` — servidor HTTP local somente leitura. Expõe `GET /api/brain`, `/api/config`, `/api/panels`, `/api/file` e `/api/branding`; valida o grafo carregado com `read_brain` antes de servir os dados.
- `import_files.py` — indexa arquivos `.md` e `.txt` UTF-8 do workspace escolhido, sem alterar os originais; grava os dados locais em `data/user/`.
- `setup.py` — verifica os arquivos contra `SHA256SUMS.txt` usando SHA-256 e, se válidos, inicia o dashboard. `--check-only` verifica sem iniciar.
- `refresh_real_data.sh` — regenera os dados pelo modo `sample` e inicia o servidor; argumentos adicionais são encaminhados ao gerador.
- `verify_package.py` — valida o manifesto SHA256 de forma independente do fluxo de inicialização.
- `check_memory_map.py` — valida o memory map MAPS.
- `build_real_data.py` — gera os dados do dashboard e o mapa de memória.

## Atualização e validação

Na raiz do pacote, regenere os dados de exemplo/atuais e inicie o servidor:

```sh
python3 build_real_data.py --mode sample
./refresh_real_data.sh
```

Para reindexar um workspace MAPS com arquivos `.md` e `.txt`:

```sh
python3 import_files.py --help
python3 setup.py --workspace <pasta-do-workspace>
```

`import_files.py` recebe o caminho do workspace como argumento posicional; `setup.py --workspace` executa essa importação e lança o dashboard. Valide o pacote e o mapa separadamente:

```sh
python3 verify_package.py
python3 check_memory_map.py
```

## Rollback

Antes de substituir uma versão ou regenerar artefatos, mantenha a pasta anterior e o ZIP correspondente. Em caso de falha, restaure a pasta/ZIP preservado; não sobrescreva o único pacote funcional.
