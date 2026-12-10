"""MLE vs Bayes (#15): the posterior mean of each parameter against its MLE.

The Bayesian estimate uses only the training data, so it is compared with two MLEs: the MLE of the same training
data, whose difference is the effect of the prior alone, and the MLE of the whole group (Section 3.2 of the
report), whose difference also includes the change from training to the whole period.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from ndt import bayes, mle, models, split
from ndt.groups import Group

RTT = ("rtt_download_ms", "rtt_upload_ms")
THROUGHPUT = ("download_mbps", "upload_mbps")


def _row(model: str, group: str, variable: str, parameter: str, full: float, train: float, posterior: float, weight):
    return {
        "modelo": model,
        "grupo": group,
        "variavel": variable,
        "parametro": parameter,
        "mle_todos": full,
        "mle_treino": train,
        "media_posterior": posterior,
        "dif_abs": posterior - train,
        "dif_rel": (posterior - train) / train,
        "dif_rel_todos": (posterior - full) / full,
        "peso_prior": weight,
    }


def mle_vs_bayes(df: pd.DataFrame, groups: tuple[Group, ...]) -> pd.DataFrame:
    """One row per (model, group, variable): MLE on all data and on training, posterior mean and differences.

    ``dif_abs`` and ``dif_rel`` compare the posterior mean with the training MLE; ``dif_rel_todos`` with the
    MLE of the whole group. ``peso_prior`` is the share of the prior in the posterior mean when it is a
    weighted average of the prior mean and the MLE: tau_n^2/tau_0^2 (Normal), (a_0+b_0)/(a_n+b_n) (Beta) and
    b_0/b_n (Gamma, for the rate beta = k/ybar).
    """
    rows = []
    for group in groups:
        everything = group.select(df)
        train, _ = split.split_group(df, group)
        for v in RTT:
            fit = bayes.normal_normal(train[v].dropna().to_numpy())
            full = mle.normal_mle(everything[v].dropna().to_numpy()).mu
            rows.append(_row("Normal", group.name, v, "mu", full, fit.mean, fit.mu_n, fit.prior_weight))

        loss = bayes.beta_binomial(models.loss_counts(train["loss_fraction"]), models.N_PACKETS)
        full = mle.binomial_mle(models.loss_counts(everything["loss_fraction"]), models.N_PACKETS).p
        weight = (loss.a0 + loss.b0) / (loss.a_n + loss.b_n)
        p_train = loss.x_tot / loss.n_tot
        rows.append(_row("Binomial", group.name, "loss_fraction", "p", full, p_train, loss.posterior_mean, weight))

        for v in THROUGHPUT:
            fit = bayes.gamma_gamma(train[v].dropna().to_numpy())
            full = mle.gamma_mle(everything[v].dropna().to_numpy()).beta
            rows.append(
                _row("Gamma", group.name, v, "beta", full, fit.k / fit.mean, fit.posterior_mean, fit.b0 / fit.b_n)
            )
    order = {"Normal": 0, "Binomial": 1, "Gamma": 2}
    table = pd.DataFrame(rows)
    table = table.sort_values(["modelo", "grupo"], key=lambda c: c.map(order) if c.name == "modelo" else c)
    return table.set_index(["modelo", "grupo", "variavel"])


def _num(value: float, digits: int) -> str:
    """``digits`` significant digits, decimal comma; scientific notation for tiny values."""
    if value != 0 and abs(value) < 1e-3:
        mantissa, exponent = f"{value:.1e}".split("e")
        return f"${mantissa.replace('.', '{,}')}\\times10^{{{int(exponent)}}}$".replace("$-", "$-")
    decimals = max(digits - 1 - int(np.floor(np.log10(abs(value)))), 0) if value else 0
    return f"{value:,.{decimals}f}".replace(",", "\\,").replace(".", "{,}").replace("-", "$-$")


def latex(table: pd.DataFrame) -> str:
    labels = {
        "rtt_download_ms": "RTT down.",
        "rtt_upload_ms": "RTT up.",
        "loss_fraction": "Perda",
        "download_mbps": "Thr. down.",
        "upload_mbps": "Thr. up.",
    }
    symbols = {"mu": "$\\mu$", "p": "$p$", "beta": "$\\beta$"}
    lines = [
        "\\begin{tabular}{lllrrrrrrr}",
        "\\toprule",
        " & & & \\multicolumn{2}{c}{$\\hat\\theta_{\\text{MLE}}$} & & \\multicolumn{2}{c}{Dif. ao MLE treino}"
        " & Dif. rel. & \\\\",
        "\\cmidrule(lr){4-5}\\cmidrule(lr){7-8}",
        "Grupo & Variável & $\\theta$ & Todos & Treino & $\\mathbb E[\\theta\\mid D]$"
        " & Absoluta & Relativa & ao MLE todos & $w$ \\\\",
        "\\midrule",
    ]
    previous = None
    for (model, group, variable), row in table.iterrows():
        if previous is not None and model != previous:
            lines.append("\\midrule")
        previous = model
        cells = [
            f"\\texttt{{{group}}}",
            labels[variable],
            symbols[row["parametro"]],
            _num(row["mle_todos"], 4),
            _num(row["mle_treino"], 4),
            _num(row["media_posterior"], 4),
            _num(row["dif_abs"], 2),
            _num(row["dif_rel"], 2),
            _num(row["dif_rel_todos"], 2),
            _num(row["peso_prior"], 2),
        ]
        lines.append(" & ".join(cells) + " \\\\")
    lines += ["\\bottomrule", "\\end{tabular}", ""]
    return "\n".join(lines)
