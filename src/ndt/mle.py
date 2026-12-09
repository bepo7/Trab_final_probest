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


@dataclass(frozen=True)
class NormalFit:
    mu: float
    sigma2: float  # MLE variance, divisor n
    n: int

    def dist(self) -> stats.rv_continuous:
        return stats.norm(self.mu, np.sqrt(self.sigma2))

    def loglik(self, r: np.ndarray) -> float:
        return float(np.sum(self.dist().logpdf(r)))


def normal_mle(r: np.ndarray) -> NormalFit:
    """MLE of Normal(mu, sigma^2): mu = mean r, sigma^2 = (1/n) sum (r_i - mean r)^2 (divisor n, not n - 1)."""
    r = np.asarray(r, dtype=float)
    if len(r) < 2:
        raise ValueError("Normal MLE needs at least two values")
    mu = r.mean()
    return NormalFit(mu=mu, sigma2=float(np.sum((r - mu) ** 2) / len(r)), n=len(r))


def normal_table(fits: dict[tuple[str, str], tuple[NormalFit, np.ndarray]]) -> pd.DataFrame:
    """One row per (group, variable): estimates, fitted mass below zero and observed vs fitted tails."""
    rows = []
    for (group, variable), (fit, r) in fits.items():
        d = fit.dist()
        rows.append(
            {
                "grupo": group,
                "variavel": variable,
                "n": fit.n,
                "mu_ms": fit.mu,
                "sigma2_ms2": fit.sigma2,
                "sigma_ms": np.sqrt(fit.sigma2),
                "massa_abaixo_de_zero": d.cdf(0),
                "q0.01_obs": np.quantile(r, 0.01),
                "q0.01_modelo": d.ppf(0.01),
                "q0.99_obs": np.quantile(r, 0.99),
                "q0.99_modelo": d.ppf(0.99),
            }
        )
    return pd.DataFrame(rows).set_index(["grupo", "variavel"])


def normal_latex(table: pd.DataFrame) -> str:
    def num(value: float, decimals: int) -> str:
        return f"{value:,.{decimals}f}".replace(",", "\\,").replace(".", "{,}").replace("-", "$-$")

    labels = {"rtt_download_ms": "Download", "rtt_upload_ms": "Upload"}
    lines = [
        "\\begin{tabular}{llrrrrrrrrr}",
        "\\toprule",
        " & & & & & & & \\multicolumn{2}{c}{$q_{0{,}01}$ (ms)} & \\multicolumn{2}{c}{$q_{0{,}99}$ (ms)} \\\\",
        "\\cmidrule(lr){8-9}\\cmidrule(lr){10-11}",
        "Grupo & RTT & $n$ & $\\hat\\mu$ (ms) & $\\hat\\sigma^2$ (ms$^2$) & $\\hat\\sigma$ (ms) & $P(R<0)$"
        " & Obs. & Mod. & Obs. & Mod. \\\\",
        "\\midrule",
    ]
    previous = None
    for (group, variable), row in table.iterrows():
        if previous is not None and group != previous:
            lines.append("\\midrule")
        label = f"\\texttt{{{group}}}" if group != previous else ""
        previous = group
        cells = [
            label,
            labels[variable],
            str(int(row["n"])),
            num(row["mu_ms"], 2),
            num(row["sigma2_ms2"], 2),
            num(row["sigma_ms"], 2),
            num(row["massa_abaixo_de_zero"], 3),
            *(num(row[c], 1) for c in ["q0.01_obs", "q0.01_modelo", "q0.99_obs", "q0.99_modelo"]),
        ]
        lines.append(" & ".join(cells) + " \\\\")
    lines += ["\\bottomrule", "\\end{tabular}", ""]
    return "\n".join(lines)
