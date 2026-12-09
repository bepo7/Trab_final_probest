"""Groups chosen from the EDA (#5). Every later step (plots, MLE, Bayes, LRT) takes its groups from here.

Part 1 (plots, MLE, Bayes): client10 and client13, opposite on all five variables, largest samples.
Part 2 (LRTs): server02 (near block, server01-03) and server04 (far block, server04-06), the largest server
of each block; each of them is tested by all 13 clients in similar numbers. Justification in docs/roadmap.md.
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from ndt.data import VARIABLES


@dataclass(frozen=True)
class Group:
    column: str  # "client" or "server"
    name: str

    def select(self, df: pd.DataFrame) -> pd.DataFrame:
        return df[df[self.column] == self.name]


PART1: tuple[Group, Group] = (Group("client", "client10"), Group("client", "client13"))
PART2: tuple[Group, Group] = (Group("server", "server02"), Group("server", "server04"))


def sizes(df: pd.DataFrame) -> pd.DataFrame:
    """Tests and valid values per variable for every chosen group."""
    rows = []
    for part, groups in (("Parte 1", PART1), ("Parte 2", PART2)):
        for group in groups:
            data = group.select(df)
            rows.append({"parte": part, "grupo": group.name, "testes": len(data), **data[VARIABLES].count().to_dict()})
    return pd.DataFrame(rows).set_index(["parte", "grupo"])


def sizes_latex(table: pd.DataFrame) -> str:
    header = "Parte & Grupo & Testes & Down. & Up. & RTT down. & RTT up. & Perda \\\\"
    lines = ["\\begin{tabular}{llrrrrrr}", "\\toprule", header, "\\midrule"]
    previous = None
    for (part, group), row in table.iterrows():
        if previous is not None and part != previous:
            lines.append("\\midrule")
        label = part if part != previous else ""
        previous = part
        counts = " & ".join(str(int(row[c])) for c in ["testes", *VARIABLES])
        lines.append(f"{label} & \\texttt{{{group}}} & {counts} \\\\")
    lines += ["\\bottomrule", "\\end{tabular}", ""]
    return "\n".join(lines)
