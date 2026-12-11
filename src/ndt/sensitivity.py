"""Posterior mean as the prior gets stronger, with its centre kept where it is.

The strength of the prior is ``n0``, the number of training tests it is worth. Each model keeps the centre of the
prior in ``ndt.bayes`` and sets the other hyperparameter from n0:

- Normal: tau_0^2 = sigma^2 / n0, so the prior weight is exactly n0 / (n0 + n);
- Beta: a_0 + b_0 = n0 n_t packets, again weight n0 / (n0 + n);
- Gamma: a_0 = n0 k and b_0 = n0 k / beta_0 (n0 tests with mean k / beta_0), weight b_0 / (b_0 + sum y).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from ndt import bayes, mle, models, split
from ndt.groups import Group

TABLE_STRENGTHS = np.array([0.01, 1.0, 10.0, 100.0, 1000.0, 10000.0])  # n0, in tests
RTT_DOWNLOAD = "rtt_download_ms"
DOWNLOAD = "download_mbps"
LOSS_PRIOR_MEAN = bayes.LOSS_PRIOR_A / (bayes.LOSS_PRIOR_A + bayes.LOSS_PRIOR_B)
THROUGHPUT_PRIOR_MEAN = bayes.THROUGHPUT_PRIOR_A / bayes.THROUGHPUT_PRIOR_B


def normal_curve(r: np.ndarray, sigma2: float, strengths: np.ndarray) -> np.ndarray:
    return np.array([bayes.normal_normal(r, tau0_2=sigma2 / n0, sigma2=sigma2).mu_n for n0 in strengths])


def beta_curve(counts: np.ndarray, strengths: np.ndarray) -> np.ndarray:
    size = models.N_PACKETS * np.asarray(strengths)
    return np.array(
        [
            bayes.beta_binomial(
                counts, models.N_PACKETS, a0=s * LOSS_PRIOR_MEAN, b0=s * (1 - LOSS_PRIOR_MEAN)
            ).posterior_mean
            for s in size
        ]
    )


def gamma_curve(y: np.ndarray, k: float, strengths: np.ndarray) -> np.ndarray:
    return np.array(
        [bayes.gamma_gamma(y, a0=n0 * k, b0=n0 * k / THROUGHPUT_PRIOR_MEAN, k=k).posterior_mean for n0 in strengths]
    )


def table(df: pd.DataFrame, groups: tuple[Group, ...], strengths: np.ndarray = TABLE_STRENGTHS) -> pd.DataFrame:
    """Posterior mean and share of the way from the MLE to the prior mean, for the download RTT, loss and rate.

    ``n0_prior_vaga`` is the strength of the prior in ``ndt.bayes``, in tests. sigma^2 and k come from all tests.
    """
    rows: dict[str, list] = {"Normal": [], "Binomial": [], "Gamma": []}

    def add(model, group, curve, estimate, prior_mean, n, vague):
        for n0, value in zip(strengths, curve, strict=True):
            rows[model].append(
                {
                    "modelo": model,
                    "grupo": group.name,
                    "n0": n0,
                    "n_treino": n,
                    "n0_prior_vaga": vague,
                    "mle_treino": estimate,
                    "media_prior": prior_mean,
                    "media_posterior": value,
                    "fracao_deslocada": (value - estimate) / (prior_mean - estimate),
                }
            )

    for group in groups:
        train, _ = split.split_group(df, group)

        r = train[RTT_DOWNLOAD].dropna().to_numpy()
        sigma2 = mle.normal_mle(group.sample(df, RTT_DOWNLOAD)).sigma2
        curve = normal_curve(r, sigma2, strengths)
        add("Normal", group, curve, r.mean(), bayes.RTT_PRIOR_MEAN, len(r), sigma2 / bayes.RTT_PRIOR_VAR)

        x = models.loss_counts(train["loss_fraction"])
        vague = (bayes.LOSS_PRIOR_A + bayes.LOSS_PRIOR_B) / models.N_PACKETS
        p_hat = x.sum() / (models.N_PACKETS * len(x))
        add("Binomial", group, beta_curve(x, strengths), p_hat, LOSS_PRIOR_MEAN, len(x), vague)

        y = train[DOWNLOAD].dropna().to_numpy()
        k = mle.gamma_mle(group.sample(df, DOWNLOAD)).k
        vague = bayes.THROUGHPUT_PRIOR_A / k
        add("Gamma", group, gamma_curve(y, k, strengths), k / y.mean(), THROUGHPUT_PRIOR_MEAN, len(y), vague)
    flat = [row for model_rows in rows.values() for row in model_rows]
    return pd.DataFrame(flat).set_index(["modelo", "grupo", "n0"])
