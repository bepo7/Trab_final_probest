# AGENTS.md

Final project for COE241/COS868 (2026.2): descriptive statistics, MLE, conjugate Bayesian inference and LRTs on M-Lab NDT measurements. Deliverable: one PDF report named `BernardoPozzato_DanielReboucas.pdf` (authors: Bernardo Pozzato and Daniel Rebouças), with a link to this repo. **Deadline: 2026-12-20 23:59.**

The scope is [`docs/enunciado.md`](docs/enunciado.md), a verbatim transcription of the assignment. Do only what it asks; if something is not in it, ask before adding it.

## Layout

- `docs/` assignment (`enunciado.md`, original PDF), progress log (`roadmap.md`)
- `data/raw/ndt_tests_corrigido.csv` dataset, read-only (the assignment calls it `ndt_tests_tratado.csv`)
- `src/ndt/` analysis code; `pipeline.py` runs every step (add new steps to `STEPS`, save only via `ctx.save_table` / `ctx.save_figure`). Analysis code writes results, never LaTeX
- `outputs/` generated tables (CSV) and figures (PDF), git-ignored, recreated on every run
- `report/` LaTeX report: `main.tex` inputs `secoes/*.tex`, one file per section; `\afazer{...}` marks what is still missing. Tables are typeset from the CSVs in `outputs/tables/` with `\tabela` (pgfplotstable, styles in `main.tex`); numbers in the text are typed in from those CSVs; figures come from `outputs/figures/` via `\graphicspath`
- `tests/` pytest

## Commands

```bash
uv sync
```

```bash
uv run ruff check --fix . && uv run ruff format .
```

```bash
uv run pytest
```

Run the full analysis (deletes and recreates `outputs/`):

```bash
uv run ndt-pipeline
```

Compile the report to `report/main.pdf` (needs [Tectonic](https://tectonic-typesetting.github.io/); run the pipeline first once figures are included):

```bash
tectonic -X compile report/main.tex
```

Copy it under the name required for the Moodle upload (git-ignored, like `main.pdf`):

```bash
cp report/main.pdf report/BernardoPozzato_DanielReboucas.pdf
```

## Course material

Formulas and worked examples are in the `bepo7/Probest` repository, `estatistica/src/` pages 04 (conjugates), 06 (MLE) and 10 (LRT). Use it to check derivations, and follow its notation.

## Rules from the assignment

- Candidate models and the Binomial packet count live in `ndt.models` (`MODELS`, `N_PACKETS = 1000`); loss counts only via `ndt.models.loss_counts` (`x_t = round(n_t p_t)`).
- Bayesian train/test data come only from `ndt.split.split_group` (chronological 70/30 per group, no seed).
- Groups for Part 1 (plots, MLE, Bayes) and Part 2 (LRTs) come only from `ndt.groups.PART1` / `PART2`.
- Load data only with `ndt.data.load` (or use `ctx.data` in a pipeline step). Working units: throughput in Mbps, RTT in ms, loss as a fraction in [0, 1]. Failed-direction sentinels are NaN: drop NaN per variable, never whole rows.
- Gamma uses shape `k` and **rate** `β` (SciPy uses `scale = 1/β`).
- Normal MLE variance divides by `n`, not `n−1`.
- `σ²` (RTT) and `k` (throughput) in the Bayesian part are the MLEs of all the group's tests (the assignment's Section 3.2 values), not of the training split; in the LRTs, the MLE of the pooled sample of both groups.
- Posterior, predictive and LRT formulas are the ones in `docs/enunciado.md`.
- Every row dropped or value changed in cleaning is counted and reported (dataset section).
- Any random split or simulation uses a fixed seed.

## Writing the report

- Cite the assignment only where it is the reason for a choice; never as a stand-in for one ("o enunciado manda", "a sugestão do enunciado").
- Every number in the text supports a claim. Exact values live in the tables; the text rounds and keeps only what the argument needs.
- Every number in the text comes from a pipeline CSV, and a claim about a figure cites it. When cutting a figure or table, revise the sentences that relied on it.
- Do not re-derive formulas the assignment already gives (the Bayesian posteriors and predictives).
- Analyse only what was asked: fit diagnostics for the Part 1 groups, no extra figures or tables because the data allows them.
- Write prose: no `\paragraph{...}` labels and no fragments such as "Resultado." or "Ressalvas.".
- A section with subsections opens with a short paragraph starting "Nesta seção, ...".
- Avoid repository internals (file names, paths, code) in the report unless they change the reader's understanding.

## Git

- Branch from `main` as `<type>/<issue>-<slug>`; open a PR to `main`.
- Every PR that resolves an issue adds an entry to [`docs/roadmap.md`](docs/roadmap.md) in that same PR, in Portuguese, written as raw material for the report: issue number and title, PR number, what was done, the formulas used (LaTeX), key numbers and where the pipeline writes them, decisions later issues depend on (units, groups, split rule, etc.) and their justification, and caveats worth discussing in the report.
- When an issue is resolved, also tell the user in chat a 2–4 line summary of what it adds to the project, and suggest the next issue to take (unblocked, earliest milestone, unblocks the most).
- Commits: one-line Conventional Commit (`type(scope): subject`), English, no body.
- No AI mentions in commits, branches, PRs or issues. AI use is described only in the report section the assignment requires.
- Issues, PR descriptions, README, docs, report and plot labels in Portuguese; code identifiers and this file in English.
