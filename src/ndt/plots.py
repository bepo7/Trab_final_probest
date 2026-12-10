"""Exploratory figures for the chosen groups (#6): histograms, boxplots and a scatter plot.

Labels are in Portuguese. Two groups always use the first two categorical colors, in a fixed order
(first group blue, second orange), so a group keeps its color in every figure.
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from ndt.bayes import BetaBinomial, GammaGamma, NormalNormal
from ndt.data import VARIABLES
from ndt.eda import INFO
from ndt.groups import Group

COLORS = ("#257de0", "#f47230")
TEXT = "#333333"
GRID = "#e5e5e5"
WIDTH = 6.3  # inches, text width of the report

plt.rcParams.update(
    {
        "font.size": 8,
        "axes.titlesize": 8.5,
        "axes.labelsize": 8,
        "xtick.labelsize": 7,
        "ytick.labelsize": 7,
        "legend.fontsize": 7,
        "axes.edgecolor": "#999999",
        "axes.labelcolor": TEXT,
        "xtick.color": TEXT,
        "ytick.color": TEXT,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.color": GRID,
        "grid.linewidth": 0.6,
        "axes.axisbelow": True,
        "pdf.fonttype": 42,
    }
)


def axis_label(variable: str) -> str:
    info = INFO[variable]
    return info.label if info.unit == "fração" else f"{info.label} ({info.unit})"


N_BINS = 40
TRIM = 0.005  # histogram x axis spans the 0.5%-99.5% quantiles; values outside are counted on the panel


def histograms(df: pd.DataFrame, variable: str, groups: tuple[Group, Group]) -> plt.Figure:
    """One panel per group, each on its own x scale so the shape of each distribution is visible.

    A few extreme values would squeeze the shape into one or two bins, so the axis covers the central 99%
    of the data and the panel says how many values fall outside it.
    """
    fig, axes = plt.subplots(1, 2, figsize=(WIDTH, 2.3), layout="constrained")
    for ax, group, color in zip(axes, groups, COLORS, strict=True):
        x = group.select(df)[variable].dropna().to_numpy()
        lo, hi = np.quantile(x, [TRIM, 1 - TRIM])
        if lo == hi:
            lo, hi = x.min(), x.max()
        outside = int(np.sum((x < lo) | (x > hi)))
        ax.hist(x, bins=np.linspace(lo, hi, N_BINS + 1), color=color, edgecolor="white", linewidth=0.4)
        note = f"; {outside} fora do eixo" if outside else ""
        ax.set_title(f"{group.name} ($n={len(x)}${note})", color=TEXT)
        ax.set_xlabel(axis_label(variable))
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("Número de testes")
    return fig


def boxplots(df: pd.DataFrame, groups: tuple[Group, Group]) -> plt.Figure:
    """One panel per variable; both groups share the y scale of the panel."""
    fig, axes = plt.subplots(1, len(VARIABLES), figsize=(WIDTH, 2.6), layout="constrained")
    for ax, variable in zip(axes, VARIABLES, strict=True):
        data = [g.select(df)[variable].dropna().to_numpy() for g in groups]
        parts = ax.boxplot(
            data,
            widths=0.55,
            patch_artist=True,
            medianprops={"color": TEXT, "linewidth": 1.2},
            whiskerprops={"color": "#777777", "linewidth": 0.8},
            capprops={"color": "#777777", "linewidth": 0.8},
            flierprops={"marker": "o", "markersize": 2.5, "markeredgewidth": 0, "alpha": 0.5},
        )
        for box, flier, color in zip(parts["boxes"], parts["fliers"], COLORS, strict=True):
            box.set(facecolor=color, edgecolor=color, alpha=0.85)
            flier.set_markerfacecolor(color)
        ax.set_xticks([1, 2], [g.name for g in groups], rotation=30, ha="right")
        ax.set_title(INFO[variable].label.replace(" de ", "\nde "), color=TEXT)
        ax.set_ylabel(INFO[variable].unit)
        ax.grid(axis="x", visible=False)
    return fig


def scatter(df: pd.DataFrame, x: str, y: str, groups: tuple[Group, Group]) -> plt.Figure:
    """Both groups on the same axes; RTT on a log scale, since it spans two orders of magnitude."""
    fig, ax = plt.subplots(figsize=(WIDTH * 0.75, 3.0), layout="constrained")
    for group, color in zip(groups, COLORS, strict=True):
        data = group.select(df)[[x, y]].dropna()
        ax.scatter(data[x], data[y], s=9, color=color, alpha=0.55, edgecolors="white", linewidths=0.3, label=group.name)
    if x.startswith("rtt"):
        ax.set_xscale("log")
    ax.set_xlabel(axis_label(x) + (" — escala log" if x.startswith("rtt") else ""))
    ax.set_ylabel(axis_label(y))
    ax.legend(frameon=False, loc="upper right", markerscale=1.8)
    return fig


def fit_diagnostics(
    samples: dict[str, np.ndarray], dists: dict[str, stats.rv_continuous], title: str, color: str
) -> plt.Figure:
    """One row per variable: histogram (density) with the fitted pdf, and QQ plot against the fitted model.

    The histogram axis covers the 0.5%-99.5% quantiles like the EDA histograms, but heights are divided by the
    full sample size, so the bars stay comparable to the fitted density.
    """
    fig, axes = plt.subplots(len(samples), 2, figsize=(WIDTH, 2.2 * len(samples)), layout="constrained", squeeze=False)
    for (variable, x), (ax_hist, ax_qq) in zip(samples.items(), axes, strict=True):
        dist = dists[variable]
        lo, hi = np.quantile(x, [TRIM, 1 - TRIM])
        counts, edges = np.histogram(x, bins=np.linspace(lo, hi, N_BINS + 1))
        heights = counts / (len(x) * np.diff(edges))
        ax_hist.bar(
            edges[:-1],
            heights,
            width=np.diff(edges),
            align="edge",
            color=color,
            edgecolor="white",
            linewidth=0.4,
            label="dados",
        )
        grid = np.linspace(lo, hi, 400)
        ax_hist.plot(grid, dist.pdf(grid), color=TEXT, linewidth=1.5, label="modelo ajustado")
        outside = int(np.sum((x < lo) | (x > hi)))
        note = f"; {outside} fora do eixo" if outside else ""
        ax_hist.set_title(f"{title}: histograma ($n={len(x)}${note})", color=TEXT)
        ax_hist.set_xlabel(axis_label(variable))
        ax_hist.set_ylabel("Densidade")
        ax_hist.grid(axis="x", visible=False)
        ax_hist.legend(frameon=True, framealpha=0.9, edgecolor="none", loc="best")

        probs = (np.arange(1, len(x) + 1) - 0.5) / len(x)
        theoretical = dist.ppf(probs)
        ax_qq.scatter(theoretical, np.sort(x), s=6, color=color, alpha=0.6, edgecolors="none")
        both = np.concatenate([theoretical, x])
        line = [both.min(), both.max()]
        ax_qq.plot(line, line, color=TEXT, linewidth=1.0, linestyle="--", label="$y=x$")
        ax_qq.set_title(f"{title}: QQ plot", color=TEXT)
        ax_qq.set_xlabel(f"Quantis do modelo ({INFO[variable].unit})")
        ax_qq.set_ylabel(f"Quantis dos dados ({INFO[variable].unit})")
        ax_qq.legend(frameon=False, loc="upper left")
    return fig


def binomial_diagnostics(
    samples: dict[str, np.ndarray], dists: dict[str, stats.rv_discrete], colors: tuple[str, ...]
) -> plt.Figure:
    """One row per group: empirical frequency of the loss counts against the fitted pmf, and a QQ plot."""
    fig, axes = plt.subplots(len(samples), 2, figsize=(WIDTH, 2.3 * len(samples)), layout="constrained", squeeze=False)
    for (group, x), (ax_pmf, ax_qq), color in zip(samples.items(), axes, colors, strict=True):
        dist = dists[group]
        top = int(max(np.quantile(x, 1 - TRIM), dist.ppf(0.9999)))
        values = np.arange(0, top + 1)
        freq = np.bincount(x[x <= top], minlength=top + 1) / len(x)
        ax_pmf.bar(values, freq, width=0.9, color=color, linewidth=0, label="dados")
        ax_pmf.plot(values, dist.pmf(values), color=TEXT, linewidth=1.3, label="Binomial ajustada")
        outside = int(np.sum(x > top))
        note = f"; {outside} fora do eixo" if outside else ""
        ax_pmf.set_title(f"{group}: frequência das contagens ($n={len(x)}${note})", color=TEXT)
        ax_pmf.set_xlabel("Pacotes perdidos em $n_t$ (contagem $x_t$)")
        ax_pmf.set_ylabel("Probabilidade")
        ax_pmf.grid(axis="x", visible=False)
        ax_pmf.legend(frameon=True, framealpha=0.9, edgecolor="none", loc="best")

        probs = (np.arange(1, len(x) + 1) - 0.5) / len(x)
        theoretical = dist.ppf(probs)
        ax_qq.scatter(theoretical, np.sort(x), s=6, color=color, alpha=0.6, edgecolors="none")
        line = [0, max(theoretical.max(), x.max())]
        ax_qq.plot(line, line, color=TEXT, linewidth=1.0, linestyle="--", label="$y=x$")
        ax_qq.set_title(f"{group}: QQ plot", color=TEXT)
        ax_qq.set_xlabel("Quantis da Binomial ajustada")
        ax_qq.set_ylabel("Quantis das contagens")
        ax_qq.legend(frameon=False, loc="upper left")
    return fig


def bayes_normal(fits: dict[str, NormalNormal], tests: dict[str, np.ndarray], title: str, color: str) -> plt.Figure:
    """One row per RTT variable: prior and posterior of mu (left), predictive against the test histogram (right).

    The left panel is zoomed on the posterior, so the
    weakly informative prior shows as an almost flat line; the training and test means are marked on it.
    """
    fig, axes = plt.subplots(len(fits), 2, figsize=(WIDTH, 2.3 * len(fits)), layout="constrained", squeeze=False)
    for (variable, fit), (ax_mu, ax_pred) in zip(fits.items(), axes, strict=True):
        x = tests[variable]
        unit = INFO[variable].unit
        posterior, prior, predictive = fit.posterior(), fit.prior(), fit.predictive()

        half = max(5 * posterior.std(), 1.3 * abs(x.mean() - fit.mu_n))
        grid = np.linspace(fit.mu_n - half, fit.mu_n + half, 400)
        ax_mu.plot(grid, posterior.pdf(grid), color=color, linewidth=2, label="posterior")
        ax_mu.plot(grid, prior.pdf(grid), color=TEXT, linewidth=1.2, linestyle="--", label="prior")
        ax_mu.axvline(fit.mean, color=TEXT, linewidth=1.0, linestyle=":", label=r"$\bar r$ (treino)")
        ax_mu.axvline(x.mean(), color=TEXT, linewidth=1.0, label="média do teste")
        ax_mu.set_title(f"{title}: $\\mu$ ({INFO[variable].label})", color=TEXT)
        ax_mu.set_xlabel(f"$\\mu$ ({unit})")
        ax_mu.set_ylabel("Densidade")
        ax_mu.set_ylim(0, 1.45 * posterior.pdf(fit.mu_n))
        ax_mu.legend(frameon=True, framealpha=1, edgecolor="none", loc="upper center", ncols=2)

        lo, hi = np.quantile(x, [TRIM, 1 - TRIM])
        lo, hi = min(lo, predictive.ppf(0.005)), max(hi, predictive.ppf(0.995))
        counts, edges = np.histogram(x, bins=np.linspace(lo, hi, N_BINS + 1))
        ax_pred.bar(
            edges[:-1],
            counts / (len(x) * np.diff(edges)),
            width=np.diff(edges),
            align="edge",
            color=color,
            edgecolor="white",
            linewidth=0.4,
            label="teste",
        )
        grid = np.linspace(lo, hi, 400)
        ax_pred.plot(grid, predictive.pdf(grid), color=TEXT, linewidth=1.5, label="preditiva")
        outside = int(np.sum((x < lo) | (x > hi)))
        note = f"; {outside} fora do eixo" if outside else ""
        ax_pred.set_title(f"{title}: teste ($n={len(x)}${note})", color=TEXT)
        ax_pred.set_xlabel(axis_label(variable))
        ax_pred.set_ylabel("Densidade")
        ax_pred.grid(axis="x", visible=False)
        ax_pred.legend(frameon=True, framealpha=0.9, edgecolor="none", loc="best")
    return fig


def bayes_beta(fits: dict[str, BetaBinomial], tests: dict[str, np.ndarray], colors: tuple[str, ...]) -> plt.Figure:
    """One panel per group: relative frequency of the test loss counts against the Beta-Binomial predictive pmf."""
    fig, axes = plt.subplots(1, len(fits), figsize=(WIDTH, 2.4), layout="constrained", squeeze=False)
    for (group, fit), ax, color in zip(fits.items(), axes[0], colors, strict=True):
        x = tests[group]
        predictive = fit.predictive()
        top = int(max(np.quantile(x, 1 - TRIM), predictive.ppf(0.9999)))
        values = np.arange(0, top + 1)
        freq = np.bincount(x[x <= top], minlength=top + 1) / len(x)
        ax.bar(values, freq, width=0.9, color=color, linewidth=0, label="teste")
        ax.plot(values, predictive.pmf(values), color=TEXT, linewidth=1.3, label="preditiva")
        outside = int(np.sum(x > top))
        note = f"; {outside} fora do eixo" if outside else ""
        ax.set_title(f"{group}: teste ($n={len(x)}${note})", color=TEXT)
        ax.set_xlabel(f"Pacotes perdidos em $n_t={fit.n_star}$")
        ax.set_ylabel("Probabilidade")
        ax.grid(axis="x", visible=False)
        ax.legend(frameon=True, framealpha=0.9, edgecolor="none", loc="best")
    return fig


def bayes_gamma(fits: dict[str, GammaGamma], tests: dict[str, np.ndarray], title: str, color: str) -> plt.Figure:
    """One panel per throughput variable: Beta-prime predictive density over the histogram of the test data."""
    fig, axes = plt.subplots(1, len(fits), figsize=(WIDTH, 2.4), layout="constrained", squeeze=False)
    for (variable, fit), ax in zip(fits.items(), axes[0], strict=True):
        x = tests[variable]
        predictive = fit.predictive()
        lo, hi = np.quantile(x, [TRIM, 1 - TRIM])
        lo, hi = min(lo, predictive.ppf(0.005)), max(hi, predictive.ppf(0.995))
        counts, edges = np.histogram(x, bins=np.linspace(lo, hi, N_BINS + 1))
        ax.bar(
            edges[:-1],
            counts / (len(x) * np.diff(edges)),
            width=np.diff(edges),
            align="edge",
            color=color,
            edgecolor="white",
            linewidth=0.4,
            label="teste",
        )
        grid = np.linspace(max(lo, 1e-9), hi, 400)
        ax.plot(grid, predictive.pdf(grid), color=TEXT, linewidth=1.5, label="preditiva")
        outside = int(np.sum((x < lo) | (x > hi)))
        note = f"; {outside} fora do eixo" if outside else ""
        ax.set_title(f"{title}: teste ($n={len(x)}${note})", color=TEXT)
        ax.set_xlabel(axis_label(variable))
        ax.set_ylabel("Densidade")
        ax.grid(axis="x", visible=False)
        ax.legend(frameon=True, framealpha=0.9, edgecolor="none", loc="best")
    return fig


def prior_sensitivity(curves: dict, strengths: np.ndarray, colors: tuple[str, ...]) -> plt.Figure:
    """One row per model, one column per group: posterior mean against the prior strength n0 (log scale).

    ``curves`` comes from ``ndt.sensitivity.curves``. Dashed line: training MLE; dotted line: prior mean;
    the vertical line marks n0 = number of training tests, and the dot the vague prior used in the report.
    """
    ylabels = {
        "Normal": r"$\mu_n$, RTT de download (ms)",
        "Binomial": r"$\mathbb{E}[p\mid D]$, perda",
        "Gamma": r"$\mathbb{E}[\beta\mid y]$, download (Mbps$^{-1}$)",
    }
    groups = list(next(iter(curves.values())))
    fig, axes = plt.subplots(len(curves), len(groups), figsize=(WIDTH, 2.0 * len(curves)), layout="constrained")
    for row, (model, by_group) in zip(axes, curves.items(), strict=True):
        for ax, group, color in zip(row, groups, colors, strict=True):
            curve, mle, prior_mean, n, vague = by_group[group]
            ax.plot(strengths, curve, color=color, linewidth=2, label="média da posterior")
            ax.axhline(mle, color=TEXT, linewidth=1.0, linestyle="--", label="MLE (treino)")
            ax.axhline(prior_mean, color=TEXT, linewidth=1.0, linestyle=":", label="média da prior")
            ax.axvline(n, color=GRID, linewidth=1.5, zorder=0)
            ax.plot([vague], [np.interp(np.log(vague), np.log(strengths), curve)], "o", color=color, markersize=5)
            ax.set_xscale("log")
            ax.set_title(f"{group}: {model}", color=TEXT)
            ax.set_xlabel("Força da prior $n_0$ (testes)")
            ax.set_ylabel(ylabels[model])
    axes[0][0].legend(frameon=True, framealpha=1, edgecolor="none", loc="center left")
    return fig
