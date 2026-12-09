# Roadmap

Registro do que já foi feito no trabalho, uma entrada por issue resolvida (a mais recente no topo). Cada PR que fecha uma issue acrescenta sua entrada aqui. O objetivo é servir de matéria-prima para a escrita do relatório: cada entrada deve ter o suficiente para virar texto sem precisar reabrir o código.

## Modelo de entrada

```markdown
### #<issue> — <título> (PR #<n>, <data>)

**O que foi feito.** O que a issue acrescenta à análise ou ao relatório.

**Fórmulas.** Expressões usadas, em LaTeX e na notação do curso (ex.: $\hat\mu = \frac{1}{n}\sum_i x_i$).

**Resultados.** Números principais e onde o pipeline grava as tabelas/figuras.

**Decisões.** Escolhas que as próximas issues precisam respeitar, com a justificativa.

**Ressalvas.** Limitações ou observações para discutir no relatório.
```

Seções sem conteúdo podem ser omitidas.

## Entradas

### #2 — Carregar, validar e descrever o dataset (PR #PRNUM, 2026-12-09)

**O que foi feito.** `ndt.data.load` lê o CSV, converte para as unidades de trabalho, trata os valores sentinela e valida o domínio; o pipeline usa essa função e entrega os dados prontos em `ctx.data`. A etapa `dataset_step` grava as tabelas da descrição do dataset. A seção "Descrição do Dataset" está escrita em `report/secoes/dataset.tex`, para ser incluída pelo esqueleto do relatório (#24).

**Resultados** (`outputs/tables/`).
- `dataset_summary.csv`: 7087 testes, 13 clientes, 7 servidores, de 2025-08-01 00:02:31 a 2025-08-30 23:54:52 (UTC).
- `dataset_cleaning.csv`: 0 linhas descartadas; 7 testes com sentinela (5 sem download, 2 sem upload).
- `dataset_counts_client.csv`, `dataset_counts_server.csv`: testes por grupo, fração do total e valores válidos por variável. Clientes entre 461 (client04, 6,5%) e 664 (client10, 9,4%). Servidores 01–06 entre 536 e 579 (7,6%–8,2%); **server07 tem 3746 testes (52,9%)**.
- `dataset_counts_client_server.csv`: tabela cruzada. Todo cliente tem 249–343 testes com server07 e 22–65 com cada um dos outros.

**Decisões.**
- Unidades de trabalho: throughput em **Mbps** ($y_{\text{Mbps}} = y_{\text{bps}}/10^6$), RTT em **ms** ($r_{\text{ms}} = 10^3\,r_{\text{s}}$), perda como **fração** $p = \text{perda}_{\%}/100 \in [0,1]$. Justificativa: valores legíveis nas tabelas (0,3–933 Mbps; 2–398 ms) e hiperparâmetros das priors em escala razoável (em bps, $\beta$ da Gamma seria da ordem de $10^{-8}$); a fração é diretamente o $p$ da Binomial e o suporte da Beta, com $x_t = n_t\,p_t$.
- Sentinelas: $-1$ (e $-0{,}001$ s no RTT de download) marcam uma direção do teste que falhou e sempre aparecem juntos nas variáveis da mesma direção (download: throughput, RTT e perda; upload: throughput e RTT). Viram `NaN` só nessas variáveis; o resto da linha é mantido. Cada análise deve descartar `NaN` por variável: $n = 7082$ para download e perda, $n = 7085$ para upload.
- Qualquer outro valor fora do domínio (throughput ou RTT $\le 0$, perda fora de $[0,1]$), coluna ausente, valor nulo ou número de clientes/servidores diferente de 13/7 interrompe o pipeline com `DatasetError`.

**Ressalvas.**
- Desbalanceamento forte de servidores: estatísticas por cliente refletem sobretudo o server07. Relevante para a escolha dos grupos (#5).
- 42,5% dos RTTs de download são múltiplos exatos de 1 ms (contra 1,1% no upload): resolução mista da medição, pode aparecer como degraus no QQ plot (#9).
- 39,5% das frações de perda são menores que 0,0005 e viram 0 perdas com $n_t = 1000$ ao arredondar $x_t = n_t\,p_t$; 20,8% já são exatamente 0. Discutir na #10/#13.

### #1 — Montar pipeline reprodutível que grava figuras e tabelas (PR #26, 2026-12-09)

**O que foi feito.** `uv run ndt-pipeline` (módulo `src/ndt/pipeline.py`) lê `data/raw/ndt_tests_corrigido.csv`, apaga e recria `outputs/` e executa em ordem as etapas registradas em `STEPS`. Por enquanto a lista está vazia: cada issue seguinte (EDA, MLE, Bayes, LRT) acrescenta sua função. Se o CSV não existir, o comando termina com código 1 e mensagem dizendo onde o arquivo deveria estar.

**Decisões.**
- Tabelas são gravadas em `outputs/tables/<nome>.csv` (6 algarismos significativos) e figuras em `outputs/figures/<nome>.pdf`, sempre por `ctx.save_table` / `ctx.save_figure`, para que o relatório LaTeX inclua os arquivos diretamente.
- Os PDFs são gravados sem data de criação, de modo que duas execuções seguidas geram arquivos byte a byte iguais (verificado em `tests/test_pipeline.py`).
- Semente fixa `SEED = 20261220` em `ndt.pipeline`, a ser usada na divisão treino/teste (#11) e nas simulações (#19).

**Ressalvas.** A reprodutibilidade byte a byte vale para a mesma versão das bibliotecas (`uv.lock`); outra versão do matplotlib pode gerar PDFs com bytes diferentes, mas com o mesmo conteúdo.

### Preparação do repositório (PR #23, 2026-12-09, sem issue)

**O que foi feito.** Repositório criado com `uv`, Ruff e pytest. `docs/enunciado.md` traz a transcrição integral do PDF e do texto do Moodle e é a referência de escopo. Backlog criado nas issues #1–#24, em seis milestones (M1 10/12 a M6 19/12), antes do prazo de 20/12 às 23:59. Ainda não há código de análise nem números do relatório.

**Dataset.** `data/raw/ndt_tests_corrigido.csv`, 7087 testes. Colunas: `timestamp` (UTC), `download_throughput_bps`, `rtt_download_sec`, `upload_throughput_bps`, `rtt_upload_sec`, `packet_loss_percent`, `client`, `server`. Unidades no arquivo: throughput em bps, RTT em segundos, perda em percentual (a escolha das unidades de trabalho fica para a #2).

**Ressalvas.** O arquivo recebido se chama `ndt_tests_corrigido.csv`, diferente do `ndt_tests_tratado.csv` citado no enunciado; mencionar na seção "Descrição do Dataset".
