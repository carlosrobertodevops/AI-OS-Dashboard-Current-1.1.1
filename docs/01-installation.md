# Instalação — AI OS Dashboard 1.1.1

## Pré-requisitos

- Python 3.11 ou superior e navegador moderno.
- Porta local livre; o padrão é `18775`.

Execute os comandos na pasta do pacote extraído.

## Verificar o pacote

Confirme a versão do Python e valide o manifesto SHA-256, os 443 arquivos listados e a correspondência exata entre o manifesto e os arquivos do pacote. Esta opção não inicia o servidor e não aceita opções de inicialização.

```sh
python3 setup.py --check-only
```

## Importar um workspace

A importação indexa arquivos `.md` e `.txt` UTF-8, sem copiar nem alterar os originais. O limite é 2.000 arquivos e 256 KB por arquivo.

```sh
python3 setup.py --workspace <pasta>
```

Em `data/user/` são gravados `brain.json` (índice) e `source.json` (pasta de origem); `config.json` e `panels.json` são criados somente se ausentes. A importação define `import_only: true`, deixa os painéis operacionais vazios e não cria `runs` em `brain.json`; por isso Today plan/tracker, Business Pulse e Pipeline ficam vazios por projeto. Para gerar dados de atividade, use:

```sh
python3 build_real_data.py --source ~/.claude --mode user --tz America/Maceio
```

Esse comando sobrescreve o grafo importado em `data/user/`.

## Iniciar e parar

`setup.py` verifica o pacote e inicia o dashboard; `server.py` inicia-o diretamente. Para abrir uma importação existente, use `--user`. Ambos aceitam `--no-open`; `server.py` aceita `--port <n>` (`0` seleciona uma porta livre; padrão `18775`). `setup.py` também aceita `--name "<titulo>"` (1–40 caracteres imprimíveis), gravado em `data/user/branding.json`.

```sh
python3 setup.py
python3 server.py --user
```

Encerre com **Ctrl+C**.

## Observações

Não abra `index.html` diretamente: ele depende dos endpoints `/api/*`. O servidor é somente leitura via HTTP e escuta apenas em `127.0.0.1`. Valida o `Host` contra `127.0.0.1:<porta>` ou `localhost:<porta>` para impedir DNS rebinding; navegação principal originada em outro site é permitida, mas recursos cross-origin são recusados.
