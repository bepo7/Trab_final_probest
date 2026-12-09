"""Train/test split for the Bayesian part (#11): chronological, 70% oldest tests of each group for training.

The assignment asks to predict the "test period", so the test set is the most recent 30% of each group's tests.
Ties in the timestamp keep the file order (stable sort), so the split is deterministic and needs no seed.
"""

from __future__ import annotations

import pandas as pd

from ndt.data import VARIABLES
from ndt.groups import Group

TRAIN_FRACTION = 0.7


def chronological_split(
    data: pd.DataFrame, train_fraction: float = TRAIN_FRACTION
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Oldest round(train_fraction * n) tests go to training, the rest to test."""
    ordered = data.sort_values("timestamp", kind="stable")
    n_train = round(train_fraction * len(ordered))
    return ordered.iloc[:n_train], ordered.iloc[n_train:]


def split_group(df: pd.DataFrame, group: Group) -> tuple[pd.DataFrame, pd.DataFrame]:
    return chronological_split(group.select(df))


def sizes(df: pd.DataFrame, groups: tuple[Group, ...]) -> pd.DataFrame:
    rows = []
    for group in groups:
        train, test = split_group(df, group)
        n = len(train) + len(test)
        rows.append(
            {
                "grupo": group.name,
                "testes": n,
                "treino": len(train),
                "teste": len(test),
                "fracao_treino": len(train) / n,
                "inicio_treino": train["timestamp"].min(),
                "fim_treino": train["timestamp"].max(),
                "inicio_teste": test["timestamp"].min(),
                "fim_teste": test["timestamp"].max(),
            }
        )
    return pd.DataFrame(rows).set_index("grupo")


def means(df: pd.DataFrame, groups: tuple[Group, ...]) -> pd.DataFrame:
    """Mean of every variable in training and in test, to show how much the test period differs."""
    rows = []
    for group in groups:
        train, test = split_group(df, group)
        for variable in VARIABLES:
            rows.append(
                {
                    "grupo": group.name,
                    "variavel": variable,
                    "media_treino": train[variable].mean(),
                    "media_teste": test[variable].mean(),
                    "dp_treino": train[variable].std(),
                    "dp_teste": test[variable].std(),
                }
            )
    return pd.DataFrame(rows).set_index(["grupo", "variavel"])


def sizes_latex(table: pd.DataFrame) -> str:
    def when(ts: pd.Timestamp) -> str:
        return ts.strftime("%d/%m %H:%M")

    lines = [
        "\\begin{tabular}{lrrrrll}",
        "\\toprule",
        "Grupo & Testes & Treino & Teste & \\% treino & Período de treino (UTC) & Período de teste (UTC) \\\\",
        "\\midrule",
    ]
    for group, row in table.iterrows():
        cells = [
            f"\\texttt{{{group}}}",
            str(int(row["testes"])),
            str(int(row["treino"])),
            str(int(row["teste"])),
            f"{100 * row['fracao_treino']:.1f}".replace(".", "{,}"),
            f"{when(row['inicio_treino'])} a {when(row['fim_treino'])}",
            f"{when(row['inicio_teste'])} a {when(row['fim_teste'])}",
        ]
        lines.append(" & ".join(cells) + " \\\\")
    lines += ["\\bottomrule", "\\end{tabular}", ""]
    return "\n".join(lines)
