"""Prior sensitivity (#16): posterior mean as the prior gets stronger, with its centre kept where it is.

The strength of the prior is ``n0``, its size in pseudo-tests: the number of training tests it is worth.
Each model keeps the centre of the prior used in #12-#14 (mu_0 = 100 ms, p_0 = 1/2, beta_0 = 0.01/Mbps) and
sets the other hyperparameter from n0:

- Normal: tau_0^2 = sigma^2 / n0, so the prior weight is exactly n0 / (n0 + n);
- Beta: a_0 + b_0 = n0 n_t packets, again weight n0 / (n0 + n);
- Gamma: a_0 = n0 k and b_0 = n0 k / beta_0 (n0 tests with mean k / beta_0), weight b_0 / (b_0 + sum y).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from ndt import bayes, mle, models, split
from ndt.groups import Group

STRENGTHS = np.logspace(-3, 4, 141)  # n0, pseudo-tests
TABLE_STRENGTHS = (0.01, 1.0, 10.0, 100.0, 1000.0, 10000.0)
RTT = "rtt_download_ms"
THROUGHPUT = "download_mbps"
LOSS_PRIOR_MEAN = bayes.LOSS_PRIOR_A / (bayes.LOSS_PRIOR_A + bayes.LOSS_PRIOR_B)
THROUGHPUT_PRIOR_MEAN = bayes.THROUGHPUT_PRIOR_A / bayes.THROUGHPUT_PRIOR_B


def normal_curve(r: np.ndarray, sigma2: float, strengths: np.ndarray = STRENGTHS) -> np.ndarray:
    return np.array([bayes.normal_normal(r, tau0_2=sigma2 / n0, sigma2=sigma2).mu_n for n0 in strengths])


def beta_curve(counts: np.ndarray, strengths: np.ndarray = STRENGTHS) -> np.ndarray:
    size = models.N_PACKETS * np.asarray(strengths)
    return np.array(
        [
            bayes.beta_binomial(
                counts, models.N_PACKETS, a0=s * LOSS_PRIOR_MEAN, b0=s * (1 - LOSS_PRIOR_MEAN)
            ).posterior_mean
            for s in size
        ]
    )


def gamma_curve(y: np.ndarray, k: float, strengths: np.ndarray = STRENGTHS) -> np.ndarray:
    return np.array(
        [bayes.gamma_gamma(y, a0=n0 * k, b0=n0 * k / THROUGHPUT_PRIOR_MEAN, k=k).posterior_mean for n0 in strengths]
    )


def curves(df: pd.DataFrame, groups: tuple[Group, ...], strengths: np.ndarray = STRENGTHS) -> dict:
    """{model: {group: (curve, mle, prior_mean, n_train, vague_n0)}} for the download RTT, loss and download rate.

    ``vague_n0`` is the strength, in pseudo-tests, of the vague prior used in #12-#14. As there, sigma^2 and k are
    the MLEs of all the group's tests (#43).
    """
    out: dict[str, dict] = {"Normal": {}, "Binomial": {}, "Gamma": {}}
    for group in groups:
        train, _ = split.split_group(df, group)
        everything = group.select(df)
        r = train[RTT].dropna().to_numpy()
        fit = bayes.normal_normal(r, sigma2=mle.normal_mle(everything[RTT].dropna().to_numpy()).sigma2)
        vague = fit.sigma2 / fit.tau0_2
        out["Normal"][group.name] = (normal_curve(r, fit.sigma2, strengths), fit.mean, fit.mu0, fit.n, vague)

        x = models.loss_counts(train["loss_fraction"])
        loss = bayes.beta_binomial(x, models.N_PACKETS)
        vague = (loss.a0 + loss.b0) / models.N_PACKETS
        out["Binomial"][group.name] = (
            beta_curve(x, strengths),
            loss.x_tot / loss.n_tot,
            LOSS_PRIOR_MEAN,
            len(x),
            vague,
        )

        y = train[THROUGHPUT].dropna().to_numpy()
        rate = bayes.gamma_gamma(y, k=mle.gamma_mle(everything[THROUGHPUT].dropna().to_numpy()).k)
        vague = rate.a0 / rate.k
        curve = gamma_curve(y, rate.k, strengths)
        out["Gamma"][group.name] = (curve, rate.k / rate.mean, THROUGHPUT_PRIOR_MEAN, rate.n, vague)
    return out


def table(df: pd.DataFrame, groups: tuple[Group, ...]) -> pd.DataFrame:
    """Posterior mean and share of the way from the MLE to the prior mean, for a few strengths n0."""
    strengths = np.array(TABLE_STRENGTHS)
    rows = []
    for model, by_group in curves(df, groups, strengths).items():
        for group, (curve, estimate, prior_mean, n, vague) in by_group.items():
            for n0, value in zip(strengths, curve, strict=True):
                rows.append(
                    {
                        "modelo": model,
                        "grupo": group,
                        "n0": n0,
                        "n_treino": n,
                        "n0_prior_vaga": vague,
                        "mle_treino": estimate,
                        "media_prior": prior_mean,
                        "media_posterior": value,
                        "fracao_deslocada": (value - estimate) / (prior_mean - estimate),
                    }
                )
    return pd.DataFrame(rows).set_index(["modelo", "grupo", "n0"])
