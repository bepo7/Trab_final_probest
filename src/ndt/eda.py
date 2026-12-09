"""Descriptive statistics per client, per server and overall (#4).

Quantiles look at the tail that means bad network performance: the low tail of throughput and the high tail
of RTT and loss, plus the quartiles for the spread. Variance and standard deviation are the sample ones
(divisor n - 1); the MLE variance (divisor n) is computed in the MLE step.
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
    unit: str  # working unit, as shown in headers
    decimals: int  # decimals for location statistics in the report tables
    quantiles: tuple[float, ...]


INFO: dict[str, Variable] = {
    "download_mbps": Variable("Throughput de download", "Mbps", 1, (0.01, 0.05, 0.10, 0.25, 0.75)),
    "upload_mbps": Variable("Throughput de upload", "Mbps", 1, (0.01, 0.05, 0.10, 0.25, 0.75)),
    "rtt_download_ms": Variable("RTT de download", "ms", 2, (0.25, 0.75, 0.90, 0.95, 0.99)),
    "rtt_upload_ms": Variable("RTT de upload", "ms", 2, (0.25, 0.75, 0.90, 0.95, 0.99)),
    "loss_fraction": Variable("Fração de perda", "fração", 4, (0.25, 0.75, 0.90, 0.95, 0.99)),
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


def _fmt(value: float, decimals: int) -> str:
    return f"{value:,.{decimals}f}".replace(",", "\\,").replace(".", "{,}")


def _fmt_sci(value: float) -> str:
    mantissa, exponent = f"{value:.2e}".split("e")
    return f"${mantissa.replace('.', '{,}')}\\times10^{{{int(exponent)}}}$"


def to_latex(table: pd.DataFrame, variable: str) -> str:
    """Booktabs tabular for the report: one block per scope, numbers with decimal comma."""
    info = INFO[variable]
    d = info.decimals
    quantiles = [q_name(q) for q in info.quantiles]
    header = ["Grupo", "$n$", "Média", "Mediana", "Variância", "D.\\,P."] + [
        f"$q_{{{q[1:].replace('.', '{,}')}}}$" for q in quantiles
    ]
    lines = [
        "\\begin{tabular}{l" + "r" * (len(header) - 1) + "}",
        "\\toprule",
        " & ".join(header) + " \\\\",
        "\\midrule",
    ]
    scopes = list(dict.fromkeys(table.index.get_level_values("escopo")))
    for i, scope in enumerate(scopes):
        if i:
            lines.append("\\midrule")
        if scope != TOTAL:
            lines.append(f"\\multicolumn{{{len(header)}}}{{l}}{{\\textit{{{scope}}}}} \\\\")
        for (_, group), row in table.loc[[scope]].iterrows():
            var = _fmt(row["variancia"], 0 if row["variancia"] >= 100 else d) if d < 4 else _fmt_sci(row["variancia"])
            cells = [
                f"\\texttt{{{group}}}" if scope != TOTAL else "\\textbf{Total}",
                str(int(row["n"])),
                _fmt(row["media"], d),
                _fmt(row["mediana"], d),
                var,
                _fmt(row["desvio_padrao"], d),
                *(_fmt(row[q], d) for q in quantiles),
            ]
            lines.append(" & ".join(cells) + " \\\\")
    lines += ["\\bottomrule", "\\end{tabular}", ""]
    return "\n".join(lines)


def with_units(table: pd.DataFrame, variable: str) -> pd.DataFrame:
    """Same table with the unit in every column name, for the CSV output."""
    unit = {"Mbps": "Mbps", "ms": "ms", "fração": "fracao"}[INFO[variable].unit]
    return table.rename(columns=lambda c: c if c == "n" else f"{c}_{unit}2" if c == "variancia" else f"{c}_{unit}")
