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


def evidence_latex(table: pd.DataFrame) -> str:
    """Rows group x variable; '--' where a check does not apply to the model."""
    labels = {
        "download_mbps": "Throughput down.",
        "upload_mbps": "Throughput up.",
        "rtt_download_ms": "RTT down.",
        "rtt_upload_ms": "RTT up.",
        "loss_fraction": "Perda (contagem)",
    }

    def num(value: float, decimals: int = 2) -> str:
        if pd.isna(value):
            return "--"
        return f"{value:.{decimals}f}".replace(".", "{,}").replace("-", "$-$")

    lines = [
        "\\begin{tabular}{llrrrrrr}",
        "\\toprule",
        "Grupo & Variável & Modelo & \\multicolumn{2}{c}{Assimetria} & $P(X<0)$ & Zeros & Disp. \\\\",
        "\\cmidrule(lr){4-5}",
        " & & & Obs. & Modelo & Normal & & Binom. \\\\",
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
            row["modelo"],
            num(row["assimetria_obs"]),
            num(row["assimetria_modelo"]),
            num(row.get("massa_abaixo_de_zero"), 3),
            num(row.get("fracao_zeros"), 3),
            num(row.get("indice_dispersao"), 1),
        ]
        lines.append(" & ".join(cells) + " \\\\")
    lines += ["\\bottomrule", "\\end{tabular}", ""]
    return "\n".join(lines)
