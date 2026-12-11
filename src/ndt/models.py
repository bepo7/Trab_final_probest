"""Candidate parametric model of each variable (#7) and the fixed packet count of the Binomial.

Throughput ~ Gamma(k, beta) (shape, rate), RTT ~ Normal(mu, sigma^2), loss count ~ Binomial(n_t, p) with
n_t = N_PACKETS. These are the models of the assignment's section 4, which the conjugate Bayesian part and the
LRTs require; ``evidence`` measures how far the data are from each of them, for the limitations discussion.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from ndt.data import VARIABLES
from ndt.groups import Group

# Packets assumed per test to turn the loss fraction into a count (assignment's suggestion, see roadmap #7).
N_PACKETS = 1000

MODELS: dict[str, str] = {
    "download_mbps": "Gamma",
    "upload_mbps": "Gamma",
    "rtt_download_ms": "Normal",
    "rtt_upload_ms": "Normal",
    "loss_fraction": "Binomial",
}
assert set(MODELS) == set(VARIABLES)


def loss_counts(fractions: pd.Series | np.ndarray, n_packets: int = N_PACKETS) -> np.ndarray:
    """x_t = round(n_t * p_t), rounding halves up; NaN (failed test direction) is dropped."""
    p = np.asarray(pd.Series(fractions).dropna(), dtype=float)
    return np.floor(n_packets * p + 0.5).astype(int)


def evidence_row(x: np.ndarray, model: str) -> dict[str, float]:
    """Observed skewness against the skewness the model implies at the sample moments, plus model-specific checks.

    Gamma: skewness = 2 CV. Normal: skewness = 0, and the fitted mass below zero. Binomial (on counts):
    skewness = (1 - 2p) / sqrt(n_t p (1 - p)), the share of zero counts and the dispersion index
    Var(x) / (n_t p (1 - p)), which is 1 under the model.
    """
    row: dict[str, float] = {"n": len(x), "assimetria_obs": float(stats.skew(x))}
    if model == "Gamma":
        row["assimetria_modelo"] = 2 * x.std() / x.mean()
    elif model == "Normal":
        row["assimetria_modelo"] = 0.0
        row["massa_abaixo_de_zero"] = float(stats.norm.cdf(0, x.mean(), x.std()))
    else:
        counts = x
        p = counts.sum() / (N_PACKETS * len(counts))
        binom_var = N_PACKETS * p * (1 - p)
        row["assimetria_modelo"] = (1 - 2 * p) / np.sqrt(binom_var)
        row["fracao_zeros"] = float(np.mean(counts == 0))
        row["indice_dispersao"] = counts.var() / binom_var
    return row


def evidence(df: pd.DataFrame, groups: tuple[Group, ...]) -> pd.DataFrame:
    rows = []
    for group in groups:
        data = group.select(df)
        for variable, model in MODELS.items():
            x = loss_counts(data[variable]) if model == "Binomial" else data[variable].dropna().to_numpy()
            rows.append({"grupo": group.name, "variavel": variable, "modelo": model, **evidence_row(x, model)})
    return pd.DataFrame(rows).set_index(["grupo", "variavel"])
