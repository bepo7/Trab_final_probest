"""Posterior means against the MLE of the same training data (the effect of the prior) and of all tests."""

from __future__ import annotations

import pandas as pd

from ndt import bayes, mle, models, split
from ndt.data import RTT, THROUGHPUT
from ndt.groups import Group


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
        train, _ = split.split_group(df, group)
        for v in RTT:
            whole = mle.normal_mle(group.sample(df, v))
            fit = bayes.normal_normal(train[v].dropna().to_numpy(), sigma2=whole.sigma2)
            full = whole.mu
            rows.append(_row("Normal", group.name, v, "mu", full, fit.mean, fit.mu_n, fit.prior_weight))

        loss = bayes.beta_binomial(models.loss_counts(train["loss_fraction"]), models.N_PACKETS)
        full = mle.binomial_mle(models.loss_counts(group.select(df)["loss_fraction"]), models.N_PACKETS).p
        weight = (loss.a0 + loss.b0) / (loss.a_n + loss.b_n)
        p_train = loss.x_tot / loss.n_tot
        rows.append(_row("Binomial", group.name, "loss_fraction", "p", full, p_train, loss.posterior_mean, weight))

        for v in THROUGHPUT:
            whole = mle.gamma_mle(group.sample(df, v))
            fit = bayes.gamma_gamma(train[v].dropna().to_numpy(), k=whole.k)
            full = whole.beta
            rows.append(
                _row("Gamma", group.name, v, "beta", full, fit.k / fit.mean, fit.posterior_mean, fit.b0 / fit.b_n)
            )
    order = {"Normal": 0, "Binomial": 1, "Gamma": 2}
    table = pd.DataFrame(rows)
    table = table.sort_values(["modelo", "grupo"], key=lambda c: c.map(order) if c.name == "modelo" else c)
    return table.set_index(["modelo", "grupo", "variavel"])
