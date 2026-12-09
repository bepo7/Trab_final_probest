"""Maximum likelihood estimators, as derived in the report (Section 4.1).

Gamma uses shape k and rate beta: f(y | k, beta) = beta^k / Gamma(k) y^(k-1) exp(-beta y).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy import optimize, special, stats


@dataclass(frozen=True)
class GammaFit:
    k: float  # shape
    beta: float  # rate, in 1 / (unit of y)
    n: int
    mean: float

    def dist(self) -> stats.rv_continuous:
        """SciPy frozen distribution (SciPy uses scale = 1 / rate)."""
        return stats.gamma(self.k, scale=1 / self.beta)

    def loglik(self, y: np.ndarray) -> float:
        return float(np.sum(self.dist().logpdf(y)))


def gamma_mle(y: np.ndarray) -> GammaFit:
    """MLE of Gamma(k, beta): k solves log k - psi(k) = log(mean y) - mean(log y); beta = k / mean y.

    The left side decreases strictly from +inf to 0 and the right side is > 0 unless all y are equal,
    so the root is unique; it is bracketed around the closed-form approximation and found with Brent's method.
    """
    y = np.asarray(y, dtype=float)
    if len(y) < 2 or np.any(y <= 0):
        raise ValueError("Gamma MLE needs at least two strictly positive values")
    mean = y.mean()
    s = np.log(mean) - np.mean(np.log(y))
    if s <= 0:
        raise ValueError("Gamma MLE is undefined when all values are equal")

    def score(k: float) -> float:
        return np.log(k) - special.digamma(k) - s

    k0 = (3 - s + np.sqrt((s - 3) ** 2 + 24 * s)) / (12 * s)  # Minka's approximation
    lo, hi = k0 / 2, k0 * 2
    while score(lo) < 0:
        lo /= 2
    while score(hi) > 0:
        hi *= 2
    k = optimize.brentq(score, lo, hi, xtol=1e-12, rtol=1e-12)
    return GammaFit(k=k, beta=k / mean, n=len(y), mean=mean)


def gamma_table(fits: dict[tuple[str, str], tuple[GammaFit, np.ndarray]]) -> pd.DataFrame:
    """One row per (group, variable): estimates and observed vs fitted spread and tails."""
    rows = []
    for (group, variable), (fit, y) in fits.items():
        d = fit.dist()
        rows.append(
            {
                "grupo": group,
                "variavel": variable,
                "n": fit.n,
                "media": fit.mean,
                "k": fit.k,
                "beta_por_Mbps": fit.beta,
                "dp_obs": y.std(),
                "dp_modelo": d.std(),
                "q0.01_obs": np.quantile(y, 0.01),
                "q0.01_modelo": d.ppf(0.01),
                "q0.99_obs": np.quantile(y, 0.99),
                "q0.99_modelo": d.ppf(0.99),
            }
        )
    return pd.DataFrame(rows).set_index(["grupo", "variavel"])


def gamma_latex(table: pd.DataFrame) -> str:
    def num(value: float, decimals: int) -> str:
        return f"{value:,.{decimals}f}".replace(",", "\\,").replace(".", "{,}")

    labels = {"download_mbps": "Download", "upload_mbps": "Upload"}
    lines = [
        "\\begin{tabular}{llrrrrrrrrrr}",
        "\\toprule",
        " & & & & & & \\multicolumn{2}{c}{D.\\,P. (Mbps)} & \\multicolumn{2}{c}{$q_{0{,}01}$ (Mbps)}"
        " & \\multicolumn{2}{c}{$q_{0{,}99}$ (Mbps)} \\\\",
        "\\cmidrule(lr){7-8}\\cmidrule(lr){9-10}\\cmidrule(lr){11-12}",
        "Grupo & Variável & $n$ & $\\bar y$ (Mbps) & $\\hat k$ & $\\hat\\beta$ (Mbps$^{-1}$)"
        " & Obs. & Mod. & Obs. & Mod. & Obs. & Mod. \\\\",
        "\\midrule",
    ]
    previous = None
    for (group, variable), row in table.iterrows():
        if previous is not None and group != previous:
            lines.append("\\midrule")
        label = f"\\texttt{{{group}}}" if group != previous else ""
        previous = group
        beta = f"{row['beta_por_Mbps']:.5f}".replace(".", "{,}")
        cells = [
            label,
            labels[variable],
            str(int(row["n"])),
            num(row["media"], 1),
            num(row["k"], 3 if row["k"] < 100 else 1),
            beta,
            *(
                num(row[c], 1)
                for c in ["dp_obs", "dp_modelo", "q0.01_obs", "q0.01_modelo", "q0.99_obs", "q0.99_modelo"]
            ),
        ]
        lines.append(" & ".join(cells) + " \\\\")
    lines += ["\\bottomrule", "\\end{tabular}", ""]
    return "\n".join(lines)
