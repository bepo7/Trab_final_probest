# Trabalho final — Probabilidade e Estatística (COE241/COS868, 2026.2)

**Autores:** Bernardo Pozzato e Daniel Rebouças

Análise estatística de 7087 testes de desempenho de rede do M-Lab NDT (13 clientes, 7 servidores, agosto de 2025): estatística descritiva, estimação por máxima verossimilhança, inferência bayesiana com *priors* conjugadas e testes de razão de verossimilhança.

O relatório entregue é `BernardoPozzato_DanielReboucas.pdf`. Este repositório tem o código que gera todas as tabelas e figuras dele.

## Organização

| Caminho | Conteúdo |
|---|---|
| `data/raw/ndt_tests_corrigido.csv` | dataset fornecido, não modificado |
| `docs/` | enunciado (PDF original e transcrição em `enunciado.md`) |
| `src/ndt/` | código da análise |
| `tests/` | testes automatizados (`pytest`) |
| `report/` | fonte LaTeX do relatório, uma seção por arquivo em `report/secoes/` |
| `outputs/` | tabelas (CSV) e figuras (PDF), geradas pelo pipeline e não versionadas |

Módulos em `src/ndt/`, na ordem do relatório:

| Módulo | Seção do relatório |
|---|---|
| `data.py` | leitura, conversão de unidades e tratamento das falhas (Descrição do Dataset) |
| `eda.py`, `plots.py`, `groups.py` | estatísticas descritivas, gráficos e escolha dos grupos (Análise Exploratória) |
| `models.py`, `mle.py` | modelos candidatos e estimadores de máxima verossimilhança |
| `split.py`, `bayes.py`, `compare.py`, `sensitivity.py` | divisão treino/teste, *posteriors*, preditivas e comparação MLE × Bayes |
| `lrt.py` | testes de razão de verossimilhança (Teste de Hipótese) |
| `pipeline.py` | executa todas as etapas e grava `outputs/` |

## Como reproduzir

Requer Python 3.12 e [uv](https://docs.astral.sh/uv/), que instala as dependências fixadas em `uv.lock`.

```bash
uv sync
```

Roda a análise completa a partir do CSV e recria `outputs/` (tabelas em `outputs/tables/`, figuras em `outputs/figures/`). O resultado é determinístico:

```bash
uv run ndt-pipeline
```

Roda os testes, que conferem cada fórmula fechada com um cálculo independente (verossimilhança direta, integração numérica ou simulação):

```bash
uv run pytest
```

Compila o relatório em `report/BernardoPozzato_DanielReboucas.pdf` a partir das tabelas e figuras geradas (requer [Tectonic](https://tectonic-typesetting.github.io/)):

```bash
tectonic -X compile report/BernardoPozzato_DanielReboucas.tex
```
