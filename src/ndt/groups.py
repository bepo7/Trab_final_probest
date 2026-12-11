"""Groups chosen from the EDA: two clients for plots, MLE and Bayes (Part 1), two servers for the LRTs (Part 2)."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from ndt.data import VARIABLES


@dataclass(frozen=True)
class Group:
    column: str  # "client" or "server"
    name: str

    def select(self, df: pd.DataFrame) -> pd.DataFrame:
        return df[df[self.column] == self.name]

    def sample(self, df: pd.DataFrame, variable: str) -> np.ndarray:
        """Values of ``variable`` in this group, without the NaN of failed test directions."""
        return self.select(df)[variable].dropna().to_numpy()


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
