"""Conjugate Bayesian inference (#12-#14): posterior from the training data, predictive against the test data.

Formulas are the ones in docs/enunciado.md. The known parameter of each likelihood (sigma^2 for RTT, k for
throughput) is the MLE on the training data, so the prediction uses no information from the test period.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy import stats

from ndt import mle

# Normal-Normal prior for the mean RTT (ms): weakly informative, the same for every group. With mu_0 = 100 ms
# and tau_0 = 100 ms, 95% of the prior mass is between about -96 and 296 ms, which covers RTTs from the same
# city to another continent without favouring any of them.
RTT_PRIOR_MEAN = 100.0
RTT_PRIOR_VAR = 100.0**2


@dataclass(frozen=True)
class NormalNormal:
    """Posterior N(mu_n, tau_n^2) of the mean of a Normal likelihood with known variance sigma^2."""

    mu0: float
    tau0_2: float
    sigma2: float
    n: int
    mean: float  # sample mean of the training data

    @property
    def tau_n2(self) -> float:
        """Eq. (4): tau_n^2 = (1/tau_0^2 + n/sigma^2)^-1."""
        return 1.0 / (1.0 / self.tau0_2 + self.n / self.sigma2)

    @property
    def mu_n(self) -> float:
        """Eq. (5): mu_n = tau_n^2 (mu_0/tau_0^2 + n rbar/sigma^2)."""
        return self.tau_n2 * (self.mu0 / self.tau0_2 + self.n * self.mean / self.sigma2)

    @property
    def prior_weight(self) -> float:
        """Share of the prior precision in the posterior precision: mu_n = w mu_0 + (1 - w) rbar."""
        return self.tau_n2 / self.tau0_2

    def prior(self) -> stats.rv_continuous:
        return stats.norm(self.mu0, np.sqrt(self.tau0_2))

    def posterior(self) -> stats.rv_continuous:
        return stats.norm(self.mu_n, np.sqrt(self.tau_n2))

    def predictive(self) -> stats.rv_continuous:
        """Eq. (6): R_new | r ~ N(mu_n, sigma^2 + tau_n^2)."""
        return stats.norm(self.mu_n, np.sqrt(self.sigma2 + self.tau_n2))


def normal_normal(
    r: np.ndarray, mu0: float = RTT_PRIOR_MEAN, tau0_2: float = RTT_PRIOR_VAR, sigma2: float | None = None
) -> NormalNormal:
    """Posterior of the mean of ``r``; ``sigma2`` defaults to the MLE variance of ``r`` (divisor n)."""
    r = np.asarray(r, dtype=float)
    if sigma2 is None:
        sigma2 = mle.normal_mle(r).sigma2
    return NormalNormal(mu0=mu0, tau0_2=tau0_2, sigma2=sigma2, n=len(r), mean=float(r.mean()))


def normal_table(fits: dict[tuple[str, str], tuple[NormalNormal, np.ndarray]]) -> pd.DataFrame:
    """One row per (group, variable): posterior, predictive mean and variance, and the test mean and variance.

    The test variance divides by n, like the MLE variance it is compared with through the predictive.
    ``cobertura_95`` is the share of test values inside the central 95% predictive interval.
    """
    rows = []
    for (group, variable), (fit, test) in fits.items():
        predictive = fit.predictive()
        rows.append(
            {
                "grupo": group,
                "variavel": variable,
                "n_treino": fit.n,
                "media_treino_ms": fit.mean,
                "sigma2_ms2": fit.sigma2,
                "mu0_ms": fit.mu0,
                "tau0_2_ms2": fit.tau0_2,
                "peso_prior": fit.prior_weight,
                "mu_n_ms": fit.mu_n,
                "tau_n2_ms2": fit.tau_n2,
                "pred_media_ms": predictive.mean(),
                "pred_var_ms2": predictive.var(),
                "n_teste": len(test),
                "teste_media_ms": test.mean(),
                "teste_var_ms2": test.var(),
                "erro_media_ms": test.mean() - predictive.mean(),
                "razao_var": test.var() / predictive.var(),
                "pred_massa_abaixo_de_zero": predictive.cdf(0),
                "cobertura_95": np.mean(np.abs(test - fit.mu_n) <= predictive.ppf(0.975) - fit.mu_n),
            }
        )
    return pd.DataFrame(rows).set_index(["grupo", "variavel"])


def _num(value: float, decimals: int) -> str:
    return f"{value:,.{decimals}f}".replace(",", "\\,").replace(".", "{,}").replace("-", "$-$")


def normal_latex(table: pd.DataFrame) -> str:
    labels = {"rtt_download_ms": "Download", "rtt_upload_ms": "Upload"}
    lines = [
        "\\begin{tabular}{llrrrrrrrrr}",
        "\\toprule",
        " & & \\multicolumn{3}{c}{Treino} & \\multicolumn{2}{c}{\\emph{Posterior}}"
        " & \\multicolumn{2}{c}{Preditiva} & \\multicolumn{2}{c}{Teste} \\\\",
        "\\cmidrule(lr){3-5}\\cmidrule(lr){6-7}\\cmidrule(lr){8-9}\\cmidrule(lr){10-11}",
        "Grupo & RTT & $n$ & $\\bar r$ & $\\hat\\sigma^2$ & $\\mu_n$ & $\\tau_n^2$"
        " & $\\mathbb E[R_{\\text{novo}}\\mid\\mathbf r]$ & Var. & Média & Var. \\\\",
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
            str(int(row["n_treino"])),
            _num(row["media_treino_ms"], 2),
            _num(row["sigma2_ms2"], 2),
            _num(row["mu_n_ms"], 2),
            _num(row["tau_n2_ms2"], 4),
            _num(row["pred_media_ms"], 2),
            _num(row["pred_var_ms2"], 2),
            _num(row["teste_media_ms"], 2),
            _num(row["teste_var_ms2"], 2),
        ]
        lines.append(" & ".join(cells) + " \\\\")
    lines += ["\\bottomrule", "\\end{tabular}", ""]
    return "\n".join(lines)
