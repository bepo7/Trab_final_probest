import numpy as np
import pytest
from scipy import stats

from ndt.mle import binomial_mle, gamma_mle, normal_mle


@pytest.mark.parametrize(("k", "beta"), [(0.7, 0.05), (2.5, 0.01), (400.0, 0.7)])
def test_gamma_mle_recovers_known_parameters(k: float, beta: float) -> None:
    y = stats.gamma.rvs(k, scale=1 / beta, size=50_000, random_state=7)
    fit = gamma_mle(y)
    assert fit.k == pytest.approx(k, rel=0.03)
    assert fit.beta == pytest.approx(beta, rel=0.03)


def test_gamma_mle_matches_scipy_fit_converted_to_rate() -> None:
    y = stats.gamma.rvs(3.2, scale=150.0, size=800, random_state=3)
    fit = gamma_mle(y)
    k_scipy, _, scale = stats.gamma.fit(y, floc=0)
    assert fit.k == pytest.approx(k_scipy, rel=1e-4)
    assert fit.beta == pytest.approx(1 / scale, rel=1e-4)
    assert fit.k / fit.beta == pytest.approx(y.mean())


def test_gamma_mle_maximizes_loglik() -> None:
    y = stats.gamma.rvs(1.5, scale=20.0, size=500, random_state=4)
    fit = gamma_mle(y)
    best = fit.loglik(y)
    for dk in (-0.01, 0.01):
        k = fit.k + dk
        assert stats.gamma.logpdf(y, k, scale=y.mean() / k).sum() < best


def test_gamma_mle_rejects_invalid_data() -> None:
    with pytest.raises(ValueError):
        gamma_mle(np.array([1.0, 1.0, 1.0]))
    with pytest.raises(ValueError):
        gamma_mle(np.array([1.0, -2.0]))


def test_normal_mle_uses_divisor_n() -> None:
    r = np.array([4.1, 5.3, 3.8, 4.9, 5.4])  # Example 6.2 of the course notes
    fit = normal_mle(r)
    assert fit.mu == pytest.approx(4.7)
    assert fit.sigma2 == pytest.approx(0.412)
    assert fit.sigma2 == pytest.approx(np.var(r, ddof=0))
    assert fit.sigma2 != pytest.approx(np.var(r, ddof=1))


def test_normal_mle_recovers_known_parameters() -> None:
    r = stats.norm.rvs(87.0, 25.0, size=100_000, random_state=5)
    fit = normal_mle(r)
    assert fit.mu == pytest.approx(87.0, abs=0.3)
    assert fit.sigma2 == pytest.approx(625.0, rel=0.02)


def test_binomial_mle_is_total_losses_over_total_packets() -> None:
    counts = stats.binom.rvs(1000, 0.035, size=20_000, random_state=6)
    fit = binomial_mle(counts, 1000)
    assert fit.p == pytest.approx(counts.sum() / (1000 * len(counts)))
    assert fit.p == pytest.approx(0.035, rel=0.01)
    assert fit.n_tot == 1000 * len(counts) and fit.x_tot == counts.sum()


def test_binomial_mle_maximizes_loglik() -> None:
    counts = np.array([3, 0, 7, 2, 5])
    fit = binomial_mle(counts, 100)
    best = stats.binom.logpmf(counts, 100, fit.p).sum()
    for p in (fit.p - 1e-3, fit.p + 1e-3):
        assert stats.binom.logpmf(counts, 100, p).sum() < best


def test_binomial_mle_rejects_counts_above_n() -> None:
    with pytest.raises(ValueError):
        binomial_mle(np.array([1, 1001]), 1000)
