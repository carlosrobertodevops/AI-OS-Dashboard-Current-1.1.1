1. Como os dados aparecem hoje

O gerador lê ~/.claude e produz um grafo por projeto:

```bash
┌─────────────────────────────────────────────┬─────────┬───────────────────────────────────────────────────────────┐
│                 Fonte real                  │   Nó    │                       Onde aparece                        │
├─────────────────────────────────────────────┼─────────┼───────────────────────────────────────────────────────────┤
│ Diretório de projeto (~/.claude/projects/*) │ area    │ Anel colorido por área (RINGS/CIRCLE/3D ORBIT)            │
├─────────────────────────────────────────────┼─────────┼───────────────────────────────────────────────────────────┤
│ Sessões do projeto                          │ routine │ Anel "ROUTINES" + linha na tabela "Today's routines"      │
├─────────────────────────────────────────────┼─────────┼───────────────────────────────────────────────────────────┤
│ Uma sessão                                  │ run     │ Ponto pequeno colado na rotina; linha por dia na TIMELINE │
├─────────────────────────────────────────────┼─────────┼───────────────────────────────────────────────────────────┤
│ Prompt do usuário                           │ note    │ Camada MEMORY (350 nós no sample → os seus prompts)       │
├─────────────────────────────────────────────┼─────────┼───────────────────────────────────────────────────────────┤
│ memory/*.md                                 │ memory  │ MEMORY                                                    │
├─────────────────────────────────────────────┼─────────┼───────────────────────────────────────────────────────────┤
│ skills/*/SKILL.md                           │ skill   │ Anel SKILLS                                               │
├─────────────────────────────────────────────┼─────────┼───────────────────────────────────────────────────────────┤
│ agents/*.md                                 │ app     │ Anel APPLICATIONS                                         │
├─────────────────────────────────────────────┼─────────┼───────────────────────────────────────────────────────────┤
│ commands/*.md                               │ host    │ APPLICATIONS                                              │
├─────────────────────────────────────────────┼─────────┼───────────────────────────────────────────────────────────┤
│ plans/*.md                                  │ plan    │ MEMORY                                                    │
└─────────────────────────────────────────────┴─────────┴───────────────────────────────────────────────────────────┘
```

Os painéis ficam reais, não fictícios: Business Pulse mostra sessions, notes, skills e cost_usd (soma de totalCostUSD dos cost-state); Pipeline Backlog mostra contagem por área; Next 14 days mostra quantas sessões houve em cada dia; o Focus mostra a última sessão e "N sessões em M projetos".

O cost-state do transcript traz modelUsage com costUSD, inputTokens, outputTokens e tokens de cache por modelo — ou seja, o gasto real do Avello por sessão do claude Code já está no dado, por modelo.

2. Cobertura por app — aqui está a lacuna

```bash
┌─────────────────┬──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┐
│       App       │                                                            Transcripts em ~/.claude?                                                             │
├─────────────────┼──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ claude Code CLI │ Sim — total                                                                                                                                      │
├─────────────────┼──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ Delta           │ Provavelmente sim: existe ~/.claude/delta-plugin/ e o plugin criou .delta/clones/ dentro do nosso pacote. Não verificado o store de transcripts. │
├─────────────────┼──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ claude Desktop  │ Não — usa armazenamento próprio, não ~/.claude/projects                                                                                          │
├─────────────────┼──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ Hermes          │ Sem evidência nenhuma nesta sessão                                                                                                               │
└─────────────────┴──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘
```

Então: hoje o dashboard mede a fatia do claude Code, não o Avello como um todo. claude Desktop e Hermes são cegos.

3. "Monitorar" — hoje é snapshot, não monitoramento

Isto é importante e honesto: o dashboard não faz polling. build_real_data.py roda, lê, grava, e acabou. Não há daemon, não há F5 automático, não há alerta de gasto.

Para virar monitoramento real, faltam três peças:

(a) Gateway como fonte de verdade do gasto. Todo app que usa Avello passa por https://avellogateway.online. Se o gateway expõe endpoint de usage/billing, um único poll traria o total cross-app. Não verifiquei se existe — testei só /v1/models e /v1/messages (ambos 200). Precisa ser confirmado na doc do Avello.

(b) Fontes locais além de ~/.claude. Já vi: ~/.claude/jobs/ (2 jobs com state.json + timeline.jsonl), ~/.claude/stats-cache.json (5 KB), ~/.claude/usage-data/, ~/.claude/telemetry/, ~/.claude/agent-flow/. Nenhum está lido hoje. jobs/ é o
candidato natural para a camada Pulse (rotinas realmente executadas) e stats-cache.json para contadores.

(c) Loop de atualização. refresh_real_data.sh já regenera e sobe o dashboard. Para automático: cron/launchd chamando o gerador + check_memory_map.py (o Card 1 do MAPS pede exatamente isso — checker noturno que sai non-zero). Mais a política de stale: o front já tem stale quando snapshot.rendered passa de 36h.

(d) Contabilidade do próprio enriquecimento. As chamadas de resumo ao Avello gastam tokens. O gateway devolve usage — dá para somar e mostrar "custo de enriquecimento: $X" separado do custo observado.

4. O que eu faria em seguida

1. Confirmar no gateway Avello se há endpoint de usage (1 requisição).
1. Ler ~/.claude/jobs/ e stats-cache.json → painel de rotinas real, com estado por job.
1. Adicionar --enrich-usage para contabilizar o custo do próprio enriquecimento.
1. Agendar refresh_real_data.sh --enrich --limit 20 por noite + check_memory_map.py, com alerta quando o custo do dia passar de um limite que você definir (essa meta é decisão sua, não derivável de telemetria).

Limite atual: o classificador de segurança desta sessão recusa qualquer comando que leia ~/.claude (motivos: PII Data Handling / Sensitive-Source Provenance). Não contornei. O gerador está pronto e validado com fixtures — a geração real precisa rodar no seu terminal:

cd ~/Workspace/Projetos/ai-os-maps/AI-OS-Dashboard-Current-1.1.1
./refresh_real_data.sh --enrich --model claude-sonnet-5 --limit 20

Backup do sample fictício em ../.backup-ai-os/data-sample-orig/.
