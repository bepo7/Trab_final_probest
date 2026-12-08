# AGENTS.md

Guide for everyone working in this repository, people and coding agents alike.

Final project for COE241/COS868 (Estatística e Modelos Probabilísticos, 2026.2). We apply descriptive statistics, maximum likelihood estimation (MLE), conjugate Bayesian inference and likelihood ratio tests (LRT) to M-Lab NDT internet measurements (throughput, RTT and packet loss for 13 clients and 7 servers). The deliverable is a single PDF report written in LaTeX, plus this repository as the reproducible code link. The assignment statement is in [`docs/enunciado.md`](docs/enunciado.md); domain terms are in [`CONTEXT.md`](CONTEXT.md).

## Where things are

| Path | Contents | Status |
|---|---|---|
| `docs/enunciado.md` | Assignment statement, summarized section by section, with the formulas we must follow | Reference |
| `CONTEXT.md` | Glossary of domain and statistical terms | Reference |
| `data/raw/` | Original dataset `ndt_tests_corrigido.csv` | Read-only |
| `src/ndt/` | Analysis package: loading, EDA, MLE, Bayes, LRT, plots | Planned (see issues) |
| `tests/` | Pytest suite: formulas checked against known values and simulations | Started |
| `outputs/` | Generated figures and tables (gitignored, rebuilt by the pipeline) | Generated |
| `report/` | LaTeX report that includes the generated figures and tables | Planned (see issues) |

Modules are created by the issue that needs them. Don't add stubs that pretend to work.

## Commands

Setup, once from the repo root:

```bash
uv sync
```

```bash
uv run pre-commit install
```

Style, from the repo root:

```bash
uv run ruff check --fix .
```

```bash
uv run ruff format .
```

Tests, from the repo root:

```bash
uv run pytest
```

Commands for the full pipeline and for compiling the report are added to this section by the issue that creates them.

## Workflow

1. **Issue:** claim the issue (see [Claiming an issue](#claiming-an-issue)). If none exists, create one and assign it first.
2. **Branch:** from an up-to-date `main`.
3. **Develop:** atomic commits, run style and tests locally.
4. **PR:** rebase on `main`, open the PR targeting `main`, closing the issue.
5. **Merge:** rebase-merge, then [clean up the branch](#after-merging).

There is no integration branch. `main` must always run the pipeline and compile the report.

## Issues and milestones

Milestones follow the assignment: M1 foundation, M2 EDA, M3 MLE, M4 Bayes, M5 LRT, M6 final delivery (2027-01-10).

### Claiming an issue

Required for people and agents, before creating a branch, editing files or writing a plan. Agents assign the authenticated `gh` user.

1. `gh issue view <n> --json state,assignees --jq '{state, assignees: [.assignees[].login]}'`
2. Closed or assigned to someone else: **stop and tell the person you work for.** Never remove someone's assignment on your own.
3. Unassigned or yours: `gh issue edit <n> --add-assignee "@me"`

Stopping work: `--remove-assignee "@me"` and comment where it stands.

### Creating issues

- Write them in Portuguese with sections: `## O que construir`, `## Critérios de aceite` (checkboxes), `## Bloqueado por`.
- Describe behavior and how to verify it; avoid file paths, which go stale.
- One milestone, at least one `area:*` label, one priority (`P0` the report is incomplete without it, `P1` strengthens, `P2` if time remains) and one size (`size:S/M/L`).

## Branches

- `<type>/<issue>-<slug>`, `<type>` a Conventional Commit type. Example: `feat/8-gamma-mle`.
- Never commit directly to `main`.
- Never put an AI agent's name in a branch name.

## Commits

- **Atomic:** one logical change per commit; tests pass at each commit that changes behavior.
- **Conventional Commits:** `type(scope): subject`, English, imperative. Scopes: `data`, `eda`, `mle`, `bayes`, `lrt`, `report`, `ci`, `docs`.
- **Body:** explain why when it isn't obvious.
- **No AI mentions** in commits, trailers, branches, PRs, issues or comments. The only place AI tools are described is the report section "Uso de Ferramentas de IA", which the assignment requires.

## Pull requests

- One issue per PR. Title in commit format; description in Portuguese with what changed, how it was verified and `Closes #<n>`.
- If the PR changes a number that appears in the report, say which table or figure changed and why.

### Before opening a PR

1. Commit, then `git pull --rebase origin main`.
2. Run style, `uv run pytest` and, if outputs changed, the full pipeline.
3. `git push --force-with-lease` (own branch only).
4. `gh pr create --base main`.

### After merging

1. Confirm the PR is `MERGED`.
2. `git switch main && git pull --rebase`
3. `git branch -d <branch>` and `git push origin --delete <branch>` if GitHub didn't delete it.

## Code style and avoiding conflicts

Formatting is automatic (Ruff + pre-commit). `.editorconfig` and `.gitattributes` fix UTF-8 and LF.

- Small PRs, rebase often.
- Never mix reformatting or unrelated renames into a feature PR.
- `uv.lock` is generated: on conflict, `git checkout origin/main -- uv.lock && uv lock`.

## Language

| Text | Language |
|---|---|
| `AGENTS.md`, `CLAUDE.md`, commits, PR titles, identifiers | English |
| Issues, PR descriptions, README, `docs/`, report, plot labels, code comments | Portuguese |

## Analysis rules

These keep the numbers in the report correct and reproducible.

- **Data is read-only.** `data/raw/` is never edited. Cleaning happens in code, and every row dropped or value changed is counted and reported in the dataset section. A silent fix makes the report impossible to check.
- **One pipeline produces every number.** Every figure and table in the report comes from code in `src/ndt/` written to `outputs/`. Never type a computed number into the LaTeX by hand; generate a `.tex` table or macro instead. Hand-copied numbers drift when the code changes.
- **Reproducible randomness.** Any split or simulation uses a fixed, documented seed.
- **Units are explicit.** Convert at load time (for example bps → Mbps, s → ms, percent → fraction) and label units on every axis and table header. Gamma and Beta–Binomial hyperparameters depend on the unit chosen.
- **Parametrization follows the assignment.** Gamma uses shape `k` and **rate** `β` (SciPy uses `scale = 1/β`). Normal MLE variance divides by `n`, not `n−1`. Mixing these up silently changes every posterior.
- **The assignment's formulas are the spec.** Posterior, predictive and LRT formulas are in `docs/enunciado.md`. Each implementation has a test comparing it to an independent computation (closed form vs numeric integration, or a simulation).
- **Plug-in values come from MLE.** RTT likelihood variance `σ²` and throughput shape `k` in the Bayesian and LRT sections are the MLE values from the MLE section, as the assignment requires.
- **Interpretation is part of the deliverable.** Each table or figure in the report is followed by a comment on what it shows. The assignment grades analysis, not only numbers.

## Keeping this file current

When a PR changes a workflow, command, structure or rule described here, update this file in the same PR. Claude-specific notes go in `CLAUDE.md`, everything else here.
