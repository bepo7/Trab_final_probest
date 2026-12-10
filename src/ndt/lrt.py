"""Likelihood ratio tests between the two Part 2 groups (#17, #18), with the closed forms of the report (Section 5).

H0: one parameter shared by both groups; H1: one per group. W = -2 log Lambda ~ chi^2_1 under H0 (Wilks).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy import stats

from ndt import mle

ALPHA = 0.05


@dataclass(frozen=True)
class LRTResult:
    n_a: int
    n_b: int
    mean_a: float
    mean_b: float
    mean: float  # pooled mean
    known: float  # k (Gamma) or sigma^2 (Normal)
    w: float
    alpha: float = ALPHA

    @property
    def critical(self) -> float:
        return float(stats.chi2.ppf(1 - self.alpha, df=1))

    @property
    def p_value(self) -> float:
        return float(stats.chi2.sf(self.w, df=1))

    @property
    def reject(self) -> bool:
        return self.w > self.critical


def gamma_lrt(a: np.ndarray, b: np.ndarray, k: float, alpha: float = ALPHA) -> LRTResult:
    """W = 2k [n_A log(Ybar / Ybar_A) + n_B log(Ybar / Ybar_B)] for Gamma(k, beta_g) with k known."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    mean = np.concatenate([a, b]).mean()
    w = 2 * k * (len(a) * np.log(mean / a.mean()) + len(b) * np.log(mean / b.mean()))
    return LRTResult(len(a), len(b), a.mean(), b.mean(), mean, k, float(w), alpha)


def gamma_k_options(a: np.ndarray, b: np.ndarray) -> dict[str, float]:
    """Candidate known shapes: the MLE of the pooled sample (the model under H0) and of each group alone."""
    return {
        "conjunto": mle.gamma_mle(np.concatenate([a, b])).k,
        "A": mle.gamma_mle(a).k,
        "B": mle.gamma_mle(b).k,
    }


def table(results: dict[tuple[str, str], LRTResult]) -> pd.DataFrame:
    """One row per (variable, choice of the known parameter)."""
    rows = []
    for (variable, choice), r in results.items():
        rows.append(
            {
                "variavel": variable,
                "parametro_conhecido": choice,
                "n_A": r.n_a,
                "n_B": r.n_b,
                "media_A": r.mean_a,
                "media_B": r.mean_b,
                "media_conjunta": r.mean,
                "valor_conhecido": r.known,
                "W_obs": r.w,
                "alpha": r.alpha,
                "valor_critico": r.critical,
                "p_valor": r.p_value,
                "rejeita_H0": r.reject,
            }
        )
    return pd.DataFrame(rows).set_index(["variavel", "parametro_conhecido"])


def _num(value: float, decimals: int) -> str:
    return f"{value:,.{decimals}f}".replace(",", "\\,").replace(".", "{,}")


def _p(value: float) -> str:
    if value >= 1e-3:
        return _num(value, 3)
    if value == 0:
        return "$<10^{-300}$"
    mantissa, exponent = f"{value:.1e}".split("e")
    return f"${mantissa.replace('.', '{,}')}\\times10^{{{int(exponent)}}}$"


def latex(table: pd.DataFrame, names: dict[str, str], labels: dict[str, str], symbol: str) -> str:
    """``names`` maps the choice of known parameter to its label; ``symbol`` is k or sigma^2."""
    lines = [
        "\\begin{tabular}{llrrrrrrrrl}",
        "\\toprule",
        f"Variável & {symbol} de & $n_A$ & $n_B$ & $\\bar Y_A$ & $\\bar Y_B$ & $\\bar Y$ & {symbol}"
        " & $W_{\\text{obs}}$ & p-valor & Decisão \\\\",
        "\\midrule",
    ]
    previous = None
    for (variable, choice), row in table.iterrows():
        if previous is not None and variable != previous:
            lines.append("\\midrule")
        label = labels[variable] if variable != previous else ""
        previous = variable
        known = row["valor_conhecido"]
        cells = [
            label,
            names[choice],
            str(int(row["n_A"])),
            str(int(row["n_B"])),
            _num(row["media_A"], 1),
            _num(row["media_B"], 1),
            _num(row["media_conjunta"], 1),
            _num(known, 4 if known < 10 else 1),
            _num(row["W_obs"], 1),
            _p(row["p_valor"]),
            "rejeita $H_0$" if row["rejeita_H0"] else "não rejeita",
        ]
        lines.append(" & ".join(cells) + " \\\\")
    lines += ["\\bottomrule", "\\end{tabular}", ""]
    return "\n".join(lines)
