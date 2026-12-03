# 04 — Interface front-end

## Estrutura

`index.html` implementa a interface em HTML, CSS e JavaScript, com D3 para o grafo. O painel tem três colunas: **Today** à esquerda (relógio, rotinas, próximos 14 dias e Gate Review), grafo central e coluna direita (Preparation/Waiting, Business Pulse e Pipeline Backlog). A faixa **Focus** apresenta PRIMARY, NEXT e PROGRESS.

O grafo oferece seis visões: **RINGS, CIRCLE, AREAS, LINKS, TIMELINE** e **3D ORBIT**. Os controles permitem alternar a fonte de dados, indicada por `data_mode` (`sample`, `local` ou `real`). O fuso padrão é `America/Maceio` (UTC−3), configurado em `clocks[0]`.

## Preferências e interação

`static/i18n.js` fornece pt-BR, en-US e es, selecionáveis na interface. `skins/day.css` e `skins/night.css` implementam os temas claro e escuro, com seletor de tema.

**Arrange** habilita a organização dos painéis por arrastar os controles `.design-grip` ou escolhendo destino. As zonas de posicionamento incluem left, right, below e bottom. As preferências de layout ficam no navegador.

## Segurança

`server.py` serve a aplicação apenas em loopback, não expõe rotas de escrita e aplica Content Security Policy (CSP) nas respostas.

## Arquivos e execução

- `index.html` — estrutura, estilos e comportamento da interface.
- `static/i18n.js` — traduções e idioma.
- `skins/day.css`, `skins/night.css` — temas.
- `server.py` — servidor local e cabeçalhos de segurança.
- `data/sample/config.json` — relógios e fuso da configuração de exemplo.

Na raiz do pacote, inicie o servidor com:

```sh
python3 server.py
```

Abra `http://127.0.0.1:8765` no navegador.
