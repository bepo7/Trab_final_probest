import numpy as np
import pytest
from scipy import stats

from ndt.mle import gamma_mle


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
