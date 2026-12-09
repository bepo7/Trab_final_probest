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

### #1 — Montar pipeline reprodutível que grava figuras e tabelas (PR #PRNUM, 2026-12-09)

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
