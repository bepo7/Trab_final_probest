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

### Preparação do repositório (PR #23, 2026-12-09, sem issue)

**O que foi feito.** Repositório criado com `uv`, Ruff e pytest. `docs/enunciado.md` traz a transcrição integral do PDF e do texto do Moodle e é a referência de escopo. Backlog criado nas issues #1–#24, em seis milestones (M1 10/12 a M6 19/12), antes do prazo de 20/12 às 23:59. Ainda não há código de análise nem números do relatório.

**Dataset.** `data/raw/ndt_tests_corrigido.csv`, 7087 testes. Colunas: `timestamp` (UTC), `download_throughput_bps`, `rtt_download_sec`, `upload_throughput_bps`, `rtt_upload_sec`, `packet_loss_percent`, `client`, `server`. Unidades no arquivo: throughput em bps, RTT em segundos, perda em percentual (a escolha das unidades de trabalho fica para a #2).

**Ressalvas.** O arquivo recebido se chama `ndt_tests_corrigido.csv`, diferente do `ndt_tests_tratado.csv` citado no enunciado; mencionar na seção "Descrição do Dataset".
