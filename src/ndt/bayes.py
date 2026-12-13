"""Conjugate Bayesian inference. Equation numbers refer to docs/enunciado.md."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy import stats

# Priors, the same for every group: N(100 ms, 100^2 ms^2) for mu, Beta(1, 1) for p, Gamma(1, 100 Mbps) for beta.
RTT_PRIOR_MEAN = 100.0
RTT_PRIOR_VAR = 100.0**2
LOSS_PRIOR_A = 1.0
LOSS_PRIOR_B = 1.0
THROUGHPUT_PRIOR_A = 1.0
THROUGHPUT_PRIOR_B = 100.0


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
    r: np.ndarray, sigma2: float, mu0: float = RTT_PRIOR_MEAN, tau0_2: float = RTT_PRIOR_VAR
) -> NormalNormal:
    """Posterior of the mean of ``r`` with known variance ``sigma2``."""
    r = np.asarray(r, dtype=float)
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


@dataclass(frozen=True)
class BetaBinomial:
    """Posterior Beta(a_n, b_n) of the loss probability from loss counts out of n_t packets per test."""

    a0: float
    b0: float
    x_tot: int
    n_tot: int
    n_tests: int
    n_star: int  # packets in a new test, the same n_t used to build the counts

    @property
    def a_n(self) -> float:
        """Eq. (10): a_n = a_0 + x_tot."""
        return self.a0 + self.x_tot

    @property
    def b_n(self) -> float:
        """Eq. (11): b_n = b_0 + (n_tot - x_tot)."""
        return self.b0 + self.n_tot - self.x_tot

    @property
    def posterior_mean(self) -> float:
        """E[p | D] = a_n / (a_n + b_n), also the predictive loss fraction, eq. (15)."""
        return self.a_n / (self.a_n + self.b_n)

    @property
    def predictive_mean(self) -> float:
        """Eq. (13): E[X_new | D] = n_* a_n / (a_n + b_n)."""
        return self.n_star * self.posterior_mean

    @property
    def predictive_var(self) -> float:
        """Eq. (14): Var[X_new | D] = n_* a_n b_n (a_n + b_n + n_*) / ((a_n + b_n)^2 (a_n + b_n + 1))."""
        a, b, n = self.a_n, self.b_n, self.n_star
        return n * a * b * (a + b + n) / ((a + b) ** 2 * (a + b + 1))

    def posterior(self) -> stats.rv_continuous:
        return stats.beta(self.a_n, self.b_n)

    def predictive(self) -> stats.rv_discrete:
        """Eq. (12): Beta-Binomial(n_*, a_n, b_n)."""
        return stats.betabinom(self.n_star, self.a_n, self.b_n)


def beta_binomial(
    counts: np.ndarray, n_packets: int, a0: float = LOSS_PRIOR_A, b0: float = LOSS_PRIOR_B
) -> BetaBinomial:
    """Posterior from loss counts ``x_t`` out of ``n_packets`` each (n_tot = n_packets * number of tests)."""
    counts = np.asarray(counts, dtype=int)
    return BetaBinomial(
        a0=a0,
        b0=b0,
        x_tot=int(counts.sum()),
        n_tot=n_packets * len(counts),
        n_tests=len(counts),
        n_star=n_packets,
    )


def beta_table(fits: dict[str, tuple[BetaBinomial, np.ndarray]]) -> pd.DataFrame:
    """One row per group: posterior, predictive mean and variance of the counts, and the test counts.

    The test variance divides by n, like the other variances compared with a model. ``cobertura_95`` is the
    share of test counts inside the central 95% predictive interval.
    """
    rows = []
    for group, (fit, test) in fits.items():
        predictive = fit.predictive()
        lo, hi = predictive.ppf(0.025), predictive.ppf(0.975)
        rows.append(
            {
                "grupo": group,
                "n_t": fit.n_star,
                "n_treino": fit.n_tests,
                "n_tot": fit.n_tot,
                "x_tot": fit.x_tot,
                "a0": fit.a0,
                "b0": fit.b0,
                "a_n": fit.a_n,
                "b_n": fit.b_n,
                "media_posterior_p": fit.posterior_mean,
                "dp_posterior_p": fit.posterior().std(),
                "pred_media_x": fit.predictive_mean,
                "pred_var_x": fit.predictive_var,
                "pred_media_fracao": fit.posterior_mean,
                "n_teste": len(test),
                "teste_media_x": test.mean(),
                "teste_var_x": test.var(),
                "teste_media_fracao": test.mean() / fit.n_star,
                "razao_var": test.var() / fit.predictive_var,
                "pred_prob_zero": predictive.pmf(0),
                "teste_fracao_zero": np.mean(test == 0),
                "pred_ic95_inf": lo,
                "pred_ic95_sup": hi,
                "cobertura_95": np.mean((test >= lo) & (test <= hi)),
            }
        )
    return pd.DataFrame(rows).set_index("grupo")


@dataclass(frozen=True)
class GammaGamma:
    """Posterior Gamma(a_n, b_n) (rate b_n) of the rate beta of a Gamma likelihood with known shape k."""

    a0: float
    b0: float  # Mbps, the rate of the prior on beta (1/Mbps)
    k: float
    n: int
    total: float  # sum of the training throughputs, Mbps
    mean: float  # sample mean of the training data, Mbps

    @property
    def a_n(self) -> float:
        """Eq. (20): a_n = a_0 + n k."""
        return self.a0 + self.n * self.k

    @property
    def b_n(self) -> float:
        """Eq. (21): b_n = b_0 + sum y_i."""
        return self.b0 + self.total

    @property
    def posterior_mean(self) -> float:
        """Eq. (22): E[beta | y] = a_n / b_n."""
        return self.a_n / self.b_n

    @property
    def predictive_mean(self) -> float:
        """Eq. (24): E[Y_new | y] = k b_n / (a_n - 1), for a_n > 1."""
        if self.a_n <= 1:
            raise ValueError("predictive mean needs a_n > 1")
        return self.k * self.b_n / (self.a_n - 1)

    @property
    def predictive_var(self) -> float:
        """Eq. (25): Var[Y_new | y] = k (k + a_n - 1) b_n^2 / ((a_n - 1)^2 (a_n - 2)), for a_n > 2."""
        a, k = self.a_n, self.k
        if a <= 2:
            raise ValueError("predictive variance needs a_n > 2")
        return k * (k + a - 1) * self.b_n**2 / ((a - 1) ** 2 * (a - 2))

    def prior(self) -> stats.rv_continuous:
        return stats.gamma(self.a0, scale=1 / self.b0)

    def posterior(self) -> stats.rv_continuous:
        return stats.gamma(self.a_n, scale=1 / self.b_n)

    def predictive(self) -> stats.rv_continuous:
        """Eq. (23): Beta-prime with shapes (k, a_n), scaled by b_n."""
        return stats.betaprime(self.k, self.a_n, scale=self.b_n)


def gamma_gamma(y: np.ndarray, k: float, a0: float = THROUGHPUT_PRIOR_A, b0: float = THROUGHPUT_PRIOR_B) -> GammaGamma:
    """Posterior of the rate of ``y`` with known shape ``k``."""
    y = np.asarray(y, dtype=float)
    return GammaGamma(a0=a0, b0=b0, k=k, n=len(y), total=float(y.sum()), mean=float(y.mean()))


def gamma_table(fits: dict[tuple[str, str], tuple[GammaGamma, np.ndarray]]) -> pd.DataFrame:
    """One row per (group, variable): posterior, predictive mean and variance, and the test mean and variance.

    The test variance divides by n. ``cobertura_95`` is the share of test values inside the central 95%
    predictive interval.
    """
    rows = []
    for (group, variable), (fit, test) in fits.items():
        lo, hi = fit.predictive().ppf([0.025, 0.975])
        rows.append(
            {
                "grupo": group,
                "variavel": variable,
                "n_treino": fit.n,
                "media_treino_mbps": fit.mean,
                "k": fit.k,
                "a0": fit.a0,
                "b0_mbps": fit.b0,
                # Throughput mean k / beta at the prior mean of beta: where the prior centres the data.
                "media_y_na_prior_mbps": fit.k * fit.b0 / fit.a0,
                "a_n": fit.a_n,
                "b_n_mbps": fit.b_n,
                "media_posterior_beta": fit.posterior_mean,
                "dp_posterior_beta": fit.posterior().std(),
                "pred_media_mbps": fit.predictive_mean,
                "pred_var_mbps2": fit.predictive_var,
                "n_teste": len(test),
                "teste_media_mbps": test.mean(),
                "teste_var_mbps2": test.var(),
                "erro_media_mbps": test.mean() - fit.predictive_mean,
                "razao_var": test.var() / fit.predictive_var,
                "pred_ic95_inf": lo,
                "pred_ic95_sup": hi,
                "cobertura_95": np.mean((test >= lo) & (test <= hi)),
            }
        )
    return pd.DataFrame(rows).set_index(["grupo", "variavel"])
