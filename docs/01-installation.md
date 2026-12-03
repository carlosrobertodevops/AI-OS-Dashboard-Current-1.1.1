# Instalação — AI OS Dashboard 1.1.1

## Pré-requisitos

- Python 3.11 ou superior.
- Navegador web moderno.

Execute os comandos a partir da pasta do pacote extraído. Para verificar a integridade dos arquivos e a versão do Python, sem iniciar o servidor:

```sh
python3 setup.py --check-only
```

## Importar um workspace

Informe uma pasta existente com arquivos `.md` e/ou `.txt` em UTF-8:

```sh
python3 setup.py --workspace <pasta>
```

A importação indexa os arquivos sem copiar nem alterar os originais. Os dados locais são gravados em `data/user/`:

- `brain.json` — índice do workspace.
- `source.json` — caminho da pasta de origem.
- `config.json` e `panels.json` — configuração e painéis locais, criados apenas se ainda não existirem.

O processo também pode criar `data/user/branding.json` quando iniciado com a opção `--name`.

## Iniciar e parar

Para iniciar o dashboard:

```sh
python3 setup.py
```

Ou, diretamente:

```sh
python3 server.py
```

Para abrir uma importação existente, use `python3 setup.py --user` ou `python3 server.py --user`. Encerre o servidor com **Ctrl+C**.

## Observações

Não abra `index.html` diretamente: o dashboard deve ser servido pelo servidor local. Ele escuta somente em `127.0.0.1`; não há escrita via HTTP.
