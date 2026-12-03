# 04 — Interface front-end

## Estrutura

Três colunas: **Today** (relógio, rotinas, próximos 14 dias e Gate Review), grafo D3 ao centro e Preparation/Waiting, Business Pulse e Pipeline Backlog à direita. **Focus** exibe PRIMARY, NEXT e PROGRESS. O grafo tem seis visões: RINGS, CIRCLE, AREAS, LINKS, TIMELINE e 3D ORBIT; D3 vem de `static/d3.min.js`.

## Fuso horário e data_mode

`window.LOCAL_TZ` assume `America/Maceio` (UTC−3) e pode ser substituído por `CFG.local_tz`, de `/api/config`. O servidor configura `clocks[0]` como Local via `AI_OS_TZ`. A interface mostra Local e Londres (UTC+0).

A barra mostra `data_mode`: `sample` (Sample data), `local` (Local files) ou `real` (Real Claude Fable 5.2 Code activity). `real` exige um dicionário `runs` em `brain.json`.

## Idioma e tema

`static/i18n.js` fornece `pt-BR`, `en-US` e `es` em `window.I18N`. As chaves são textos-fonte em inglês; sem tradução, o inglês permanece. `#langSelect` atualiza seletores estáticos e painéis; persiste em `localStorage` (`cc-lang`). `#themeToggle` alterna `skins/night.css` e `skins/day.css`; persiste em `cc-theme`.

## Construção da interface

`index.html` é gerado; edite `source/`. `rebuild.py` injeta `adjust.css`, `workspace.css` e `layout-controls.css` antes de `#os`, e anexa `layout-state.js`, `layout-drag.js`, `settings.js` e `workspace.js`. Alterações só no HTML gerado se perdem na reconstrução.

Em `source/base.html`, declare `const $ = s => document.querySelector(s)` no topo do script principal, antes de `applyTheme`, `applyI18n`, `setLang` e `initLangTheme`. Se `$` ficar dentro de `window.__boot`, essas funções lançam `ReferenceError`, o boot falha e os painéis ficam em “Loading …”.

## Arrange e preferências

**Arrange** reposiciona painéis por `.design-grip`, nas zonas `left`, `right`, `below` e `bottom`. Preferências locais persistem em `aios-current-layout-v1.1`.

## Segurança

`server.py` serve apenas em loopback, não oferece rotas de escrita, calcula hashes CSP para scripts inline e rejeita `Host` fora de `127.0.0.1:<porta>` e `localhost:<porta>` (defesa contra DNS rebinding).

## Arquivos e execução

- `source/` — fonte editável, estilos, scripts, `defaults.json` e `rebuild.py`.
- `index.html` — artefato gerado; não editar.
- `static/i18n.js`, `static/d3.min.js`, `static/present.js` — idioma, grafo e apresentação.
- `skins/night.css`, `skins/day.css` — temas.
- `server.py` — servidor; porta padrão **18775**.

```sh
python3 server.py
```

Acesse `http://127.0.0.1:18775`.
