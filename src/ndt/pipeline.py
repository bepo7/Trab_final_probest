"""Reads the raw CSV and writes every table and figure of the report to the outputs folder.

Each step in ``STEPS`` writes only through ``Context.save_table`` and ``Context.save_figure``, which keep the files
byte-identical between runs.
"""

from __future__ import annotations

import argparse
import shutil
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from ndt import bayes, compare, eda, groups, lrt, mle, models, plots, sensitivity, split  # noqa: E402
from ndt.data import RTT, THROUGHPUT, VARIABLES, CleaningReport, DatasetError, counts_by, load, summary  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DATA = ROOT / "data" / "raw" / "ndt_tests_corrigido.csv"
DEFAULT_OUTPUTS = ROOT / "outputs"


@dataclass(frozen=True)
class Context:
    data: pd.DataFrame  # validated, in working units
    cleaning: CleaningReport
    outputs: Path

    @property
    def tables(self) -> Path:
        return self.outputs / "tables"

    @property
    def figures(self) -> Path:
        return self.outputs / "figures"

    def save_table(self, df: pd.DataFrame, name: str, *, index: bool = True) -> Path:
        """Write ``df`` as CSV to ``tables/<name>.csv``."""
        path = self.tables / f"{name}.csv"
        df.to_csv(path, index=index, float_format="%.6g", lineterminator="\n")
        return path

    def save_figure(self, fig: plt.Figure, name: str) -> Path:
        """Write ``fig`` as PDF to ``figures/<name>.pdf`` without timestamps, then close it."""
        path = self.figures / f"{name}.pdf"
        fig.savefig(path, metadata={"CreationDate": None, "ModDate": None, "Producer": None})
        plt.close(fig)
        return path


Step = Callable[[Context], None]


def dataset_step(ctx: Context) -> None:
    """Dataset description: period, cleaning counts and tests per client and per server."""
    ctx.save_table(summary(ctx.data), "dataset_summary")
    ctx.save_table(ctx.cleaning.as_table(), "dataset_cleaning")
    ctx.save_table(counts_by(ctx.data, "client"), "dataset_counts_client")
    ctx.save_table(counts_by(ctx.data, "server"), "dataset_counts_server")
    ctx.save_table(pd.crosstab(ctx.data["client"], ctx.data["server"]), "dataset_counts_client_server")


def descriptive_step(ctx: Context) -> None:
    """Descriptive statistics: one table per variable, with every client, every server and the total."""
    for variable in VARIABLES:
        table = eda.stats_table(ctx.data, variable)
        ctx.save_table(eda.with_units(table, variable), f"eda_stats_{variable}")


def groups_step(ctx: Context) -> None:
    """Sample sizes of the groups chosen for Part 1 and Part 2."""
    table = groups.sizes(ctx.data)
    ctx.save_table(table, "groups_sizes")


def plots_step(ctx: Context) -> None:
    """Exploratory figures: histograms and boxplots of the Part 1 groups, boxplots of Part 2, one scatter."""
    for variable in VARIABLES:
        ctx.save_figure(plots.histograms(ctx.data, variable, groups.PART1), f"eda_hist_{variable}")
    ctx.save_figure(plots.boxplots(ctx.data, groups.PART1), "eda_box_part1")
    ctx.save_figure(plots.boxplots(ctx.data, groups.PART2), "eda_box_part2")
    ctx.save_figure(
        plots.scatter(ctx.data, "rtt_download_ms", "download_mbps", groups.PART1), "eda_scatter_rtt_download"
    )


def models_step(ctx: Context) -> None:
    """Evidence for the candidate models in every chosen group."""
    table = models.evidence(ctx.data, groups.PART1 + groups.PART2)
    ctx.save_table(table, "models_evidence")


def gamma_mle_step(ctx: Context) -> None:
    """Gamma MLE of throughput for every chosen group, with fit diagnostics for Part 1."""
    fits = {}
    for group, color in zip(groups.PART1 + groups.PART2, plots.COLORS * 2, strict=True):
        samples = {v: group.sample(ctx.data, v) for v in THROUGHPUT}
        group_fits = {v: mle.gamma_mle(y) for v, y in samples.items()}
        fits.update({(group.name, v): (group_fits[v], samples[v]) for v in THROUGHPUT})
        dists = {v: f.dist() for v, f in group_fits.items()}
        if group in groups.PART1:
            ctx.save_figure(plots.fit_diagnostics(samples, dists, group.name, color), f"mle_gamma_{group.name}")
    table = mle.gamma_table(fits)
    ctx.save_table(table, "mle_gamma")


def normal_mle_step(ctx: Context) -> None:
    """Normal MLE of RTT for every chosen group, with fit diagnostics for Part 1."""
    fits = {}
    for group, color in zip(groups.PART1 + groups.PART2, plots.COLORS * 2, strict=True):
        samples = {v: group.sample(ctx.data, v) for v in RTT}
        group_fits = {v: mle.normal_mle(r) for v, r in samples.items()}
        fits.update({(group.name, v): (group_fits[v], samples[v]) for v in RTT})
        dists = {v: f.dist() for v, f in group_fits.items()}
        if group in groups.PART1:
            ctx.save_figure(plots.fit_diagnostics(samples, dists, group.name, color), f"mle_normal_{group.name}")
    table = mle.normal_table(fits)
    ctx.save_table(table, "mle_normal")


def binomial_mle_step(ctx: Context) -> None:
    """Binomial MLE of the loss counts for the Part 1 groups, with pmf and QQ plots."""
    samples = {g.name: models.loss_counts(g.select(ctx.data)["loss_fraction"]) for g in groups.PART1}
    fits = {name: mle.binomial_mle(x, models.N_PACKETS) for name, x in samples.items()}
    dists = {name: fit.dist() for name, fit in fits.items()}
    ctx.save_figure(plots.binomial_diagnostics(samples, dists, plots.COLORS), "mle_binomial")
    table = mle.binomial_table({name: (fits[name], samples[name]) for name in samples})
    # Share of tests with loss exactly zero, before rounding n_t * p_t to a count.
    table["perda_nula_obs"] = [(g.select(ctx.data)["loss_fraction"].dropna() == 0).mean() for g in groups.PART1]
    ctx.save_table(table, "mle_binomial")


def split_step(ctx: Context) -> None:
    """Chronological 70/30 train/test split of the Part 1 groups."""
    sizes = split.sizes(ctx.data, groups.PART1)
    ctx.save_table(sizes, "split_sizes")
    ctx.save_table(split.means(ctx.data, groups.PART1), "split_means")


def bayes_normal_step(ctx: Context) -> None:
    """Normal-Normal for the mean RTT: posterior from training, predictive against test, sigma^2 from all tests."""
    fits = {}
    for group, color in zip(groups.PART1, plots.COLORS, strict=True):
        train, test = split.split_group(ctx.data, group)
        sigma2 = {v: mle.normal_mle(group.sample(ctx.data, v)).sigma2 for v in RTT}
        group_fits = {v: bayes.normal_normal(train[v].dropna().to_numpy(), sigma2=sigma2[v]) for v in RTT}
        tests = {v: test[v].dropna().to_numpy() for v in RTT}
        fits.update({(group.name, v): (group_fits[v], tests[v]) for v in RTT})
        ctx.save_figure(plots.bayes_normal(group_fits, tests, group.name, color), f"bayes_normal_{group.name}")
    table = bayes.normal_table(fits)
    ctx.save_table(table, "bayes_normal")


def bayes_beta_step(ctx: Context) -> None:
    """Beta-Binomial inference of the loss probability: posterior on the training counts, predictive vs test."""
    fits, tests = {}, {}
    for group in groups.PART1:
        train, test = split.split_group(ctx.data, group)
        fits[group.name] = bayes.beta_binomial(models.loss_counts(train["loss_fraction"]), models.N_PACKETS)
        tests[group.name] = models.loss_counts(test["loss_fraction"])
    ctx.save_figure(plots.bayes_beta(fits, tests, plots.COLORS), "bayes_beta")
    table = bayes.beta_table({name: (fits[name], tests[name]) for name in fits})
    ctx.save_table(table, "bayes_beta")


def bayes_gamma_step(ctx: Context) -> None:
    """Gamma-Gamma for the throughput rate: posterior from training, predictive against test, k from all tests."""
    fits = {}
    for group, color in zip(groups.PART1, plots.COLORS, strict=True):
        train, test = split.split_group(ctx.data, group)
        k = {v: mle.gamma_mle(group.sample(ctx.data, v)).k for v in THROUGHPUT}
        group_fits = {v: bayes.gamma_gamma(train[v].dropna().to_numpy(), k=k[v]) for v in THROUGHPUT}
        tests = {v: test[v].dropna().to_numpy() for v in THROUGHPUT}
        fits.update({(group.name, v): (group_fits[v], tests[v]) for v in THROUGHPUT})
        ctx.save_figure(plots.bayes_gamma(group_fits, tests, group.name, color), f"bayes_gamma_{group.name}")
    table = bayes.gamma_table(fits)
    ctx.save_table(table, "bayes_gamma")


def mle_vs_bayes_step(ctx: Context) -> None:
    """Posterior means against the MLEs on the training data and on the whole group."""
    table = compare.mle_vs_bayes(ctx.data, groups.PART1)
    ctx.save_table(table, "mle_vs_bayes")


def prior_sensitivity_step(ctx: Context) -> None:
    """Posterior mean as the prior gets stronger, with the same centre."""
    ctx.save_table(sensitivity.table(ctx.data, groups.PART1), "prior_sensitivity")


def lrt_gamma_step(ctx: Context) -> None:
    """Gamma LRT between the Part 2 servers, with k from the pooled sample and from each server."""
    group_a, group_b = groups.PART2
    results = {}
    for v in THROUGHPUT:
        a, b = group_a.sample(ctx.data, v), group_b.sample(ctx.data, v)
        for choice, k in lrt.gamma_k_options(a, b).items():
            results[(v, choice)] = lrt.gamma_lrt(a, b, k)
    table = lrt.table(results)
    ctx.save_table(table, "lrt_gamma")


def lrt_normal_step(ctx: Context) -> None:
    """Normal LRT between the Part 2 servers, with sigma^2 from the pooled sample and from each server."""
    group_a, group_b = groups.PART2
    results = {}
    for v in RTT:
        a, b = group_a.sample(ctx.data, v), group_b.sample(ctx.data, v)
        for choice, sigma2 in lrt.normal_sigma2_options(a, b).items():
            results[(v, choice)] = lrt.normal_lrt(a, b, sigma2)
    ctx.save_table(lrt.table(results), "lrt_normal")


STEPS: list[Step] = [
    dataset_step,
    descriptive_step,
    groups_step,
    plots_step,
    models_step,
    gamma_mle_step,
    normal_mle_step,
    binomial_mle_step,
    split_step,
    bayes_normal_step,
    bayes_beta_step,
    bayes_gamma_step,
    mle_vs_bayes_step,
    prior_sensitivity_step,
    lrt_gamma_step,
    lrt_normal_step,
]


def reset_outputs(outputs: Path) -> None:
    if outputs.exists():
        unexpected = sorted(p.name for p in outputs.iterdir() if p.name not in {"tables", "figures"})
        if unexpected:
            raise DatasetError(f"{outputs} não parece uma pasta de saídas (contém {unexpected[:3]}); nada foi apagado")
        shutil.rmtree(outputs)
    (outputs / "tables").mkdir(parents=True)
    (outputs / "figures").mkdir(parents=True)


def run(data_path: Path = DEFAULT_DATA, outputs: Path = DEFAULT_OUTPUTS, steps: list[Step] | None = None) -> Context:
    """Run every step from scratch: recreate ``outputs`` and write all results into it."""
    data, cleaning = load(data_path)
    reset_outputs(outputs)
    ctx = Context(data=data, cleaning=cleaning, outputs=outputs)
    for step in STEPS if steps is None else steps:
        step(ctx)
    return ctx


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Roda a análise completa e grava figuras e tabelas.")
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA, help="CSV de entrada")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUTPUTS, help="pasta de saídas (recriada do zero)")
    args = parser.parse_args(argv)
    try:
        ctx = run(args.data, args.out)
    except DatasetError as err:
        print(f"erro: {err}", file=sys.stderr)
        return 1
    n_files = sum(1 for p in ctx.outputs.rglob("*") if p.is_file())
    print(f"{len(ctx.data)} linhas lidas; {n_files} arquivos gravados em {ctx.outputs}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
