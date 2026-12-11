"""Descriptive statistics per client, per server and overall.

Quantiles cover the tail that means bad performance (low throughput, high RTT and loss) and the quartiles.
Variance and standard deviation use divisor n - 1.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from ndt.data import VARIABLES

GROUPS: dict[str, str] = {"client": "Clientes", "server": "Servidores"}
TOTAL = "Total"


@dataclass(frozen=True)
class Variable:
    label: str  # Portuguese, for captions and plot labels
    unit: str
    quantiles: tuple[float, ...]


INFO: dict[str, Variable] = {
    "download_mbps": Variable("Throughput de download", "Mbps", (0.01, 0.05, 0.10, 0.25, 0.75)),
    "upload_mbps": Variable("Throughput de upload", "Mbps", (0.01, 0.05, 0.10, 0.25, 0.75)),
    "rtt_download_ms": Variable("RTT de download", "ms", (0.25, 0.75, 0.90, 0.95, 0.99)),
    "rtt_upload_ms": Variable("RTT de upload", "ms", (0.25, 0.75, 0.90, 0.95, 0.99)),
    "loss_fraction": Variable("Fração de perda", "fração", (0.25, 0.75, 0.90, 0.95, 0.99)),
}
assert set(INFO) == set(VARIABLES)


def q_name(q: float) -> str:
    return f"q{q:.2f}"


def describe(values: pd.Series, quantiles: tuple[float, ...]) -> dict[str, float]:
    """Summary of one sample; NaN (failed test direction) is dropped first."""
    x = values.dropna().to_numpy(dtype=float)
    stats = {
        "n": len(x),
        "media": x.mean(),
        "mediana": np.median(x),
        "variancia": x.var(ddof=1),
        "desvio_padrao": x.std(ddof=1),
    }
    stats.update({q_name(q): np.quantile(x, q) for q in quantiles})
    return stats


def stats_table(df: pd.DataFrame, variable: str) -> pd.DataFrame:
    """Statistics of ``variable`` for every client, every server and the whole dataset.

    Index: (escopo, grupo), with escopo in GROUPS values or TOTAL.
    """
    quantiles = INFO[variable].quantiles
    rows = {}
    for column, scope in GROUPS.items():
        for group, values in df.groupby(column, observed=True)[variable]:
            rows[(scope, group)] = describe(values, quantiles)
    rows[(TOTAL, TOTAL)] = describe(df[variable], quantiles)
    table = pd.DataFrame.from_dict(rows, orient="index")
    table.index = pd.MultiIndex.from_tuples(table.index, names=["escopo", "grupo"])
    table["n"] = table["n"].astype(int)
    return table


def with_units(table: pd.DataFrame, variable: str) -> pd.DataFrame:
    """Same table with the unit in every column name, for the CSV output."""
    unit = {"Mbps": "Mbps", "ms": "ms", "fração": "fracao"}[INFO[variable].unit]
    return table.rename(columns=lambda c: c if c == "n" else f"{c}_{unit}2" if c == "variancia" else f"{c}_{unit}")
