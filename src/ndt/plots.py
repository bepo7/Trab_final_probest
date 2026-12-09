"""Exploratory figures for the chosen groups (#6): histograms, boxplots and a scatter plot.

Labels are in Portuguese. Two groups always use the first two categorical colors, in a fixed order
(first group blue, second orange), so a group keeps its color in every figure.
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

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
