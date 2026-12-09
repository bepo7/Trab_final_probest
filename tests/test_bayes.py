import numpy as np
import pytest
from scipy import stats

from ndt.bayes import normal_normal, normal_table


@pytest.fixture
def rtt() -> np.ndarray:
    return np.random.default_rng(20261220).normal(40.0, 15.0, size=60)


def test_normal_normal_matches_grid_posterior(rtt: np.ndarray) -> None:
    """Conjugate N(mu_n, tau_n^2) equals prior x likelihood normalized on a grid."""
    fit = normal_normal(rtt, mu0=10.0, tau0_2=5.0**2)
    grid = np.linspace(0.0, 80.0, 40001)
    step = grid[1] - grid[0]
    log_post = stats.norm(fit.mu0, np.sqrt(fit.tau0_2)).logpdf(grid) + np.array(
        [stats.norm(m, np.sqrt(fit.sigma2)).logpdf(rtt).sum() for m in grid]
    )
    post = np.exp(log_post - log_post.max())
    post /= post.sum() * step
    mean = np.sum(grid * post) * step
    var = np.sum((grid - mean) ** 2 * post) * step
    assert mean == pytest.approx(fit.mu_n, rel=1e-6)
    assert var == pytest.approx(fit.tau_n2, rel=1e-4)
    assert np.max(np.abs(post - fit.posterior().pdf(grid))) < 1e-4


def test_sigma2_defaults_to_mle_and_predictive_adds_variances(rtt: np.ndarray) -> None:
    fit = normal_normal(rtt)
    assert fit.sigma2 == pytest.approx(np.var(rtt))  # divisor n
    assert fit.predictive().mean() == pytest.approx(fit.mu_n)
    assert fit.predictive().var() == pytest.approx(fit.sigma2 + fit.tau_n2)


def test_posterior_mean_is_precision_weighted(rtt: np.ndarray) -> None:
    fit = normal_normal(rtt, mu0=0.0, tau0_2=1.0, sigma2=225.0)
    w = fit.prior_weight
    assert 0 < w < 1
    assert fit.mu_n == pytest.approx(w * fit.mu0 + (1 - w) * rtt.mean())
    vague = normal_normal(rtt, mu0=0.0, tau0_2=1e12, sigma2=225.0)
    assert vague.mu_n == pytest.approx(rtt.mean())
    assert vague.tau_n2 == pytest.approx(225.0 / len(rtt))


def test_normal_table_compares_with_test(rtt: np.ndarray) -> None:
    fit = normal_normal(rtt[:40])
    table = normal_table({("g", "rtt_download_ms"): (fit, rtt[40:])})
    row = table.loc[("g", "rtt_download_ms")]
    assert row["n_teste"] == 20
    assert row["teste_var_ms2"] == pytest.approx(np.var(rtt[40:]))
    assert row["erro_media_ms"] == pytest.approx(rtt[40:].mean() - fit.mu_n)


def test_coverage_of_a_well_specified_model_is_near_95() -> None:
    rng = np.random.default_rng(20261220)
    fit = normal_normal(rng.normal(0.0, 1.0, size=2000))
    table = normal_table({("g", "rtt_download_ms"): (fit, rng.normal(0.0, 1.0, size=4000))})
    assert table["cobertura_95"].iloc[0] == pytest.approx(0.95, abs=0.015)
