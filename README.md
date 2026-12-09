# Trabalho final — Probabilidade e Estatística (COE241/COS868)

Análise estatística de medições de desempenho de rede (M-Lab NDT): estatística descritiva, máxima verossimilhança, inferência bayesiana com priors conjugadas e testes de razão de verossimilhança.

- Enunciado (transcrição integral): [`docs/enunciado.md`](docs/enunciado.md)
- Regras e comandos: [`AGENTS.md`](AGENTS.md)

## Como rodar

Requer [uv](https://docs.astral.sh/uv/).

```bash
uv sync
```

```bash
uv run pytest
```

Roda a análise completa a partir do CSV e recria `outputs/` (tabelas em `outputs/tables/`, figuras em `outputs/figures/`):

```bash
uv run ndt-pipeline
```
