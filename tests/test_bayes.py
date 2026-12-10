import numpy as np
import pytest
from scipy import stats

from ndt.bayes import beta_binomial, beta_table, gamma_gamma, normal_normal, normal_table
from ndt.mle import gamma_mle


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


@pytest.fixture
def counts() -> np.ndarray:
    return np.random.default_rng(20261220).binomial(1000, 0.02, size=80)


def test_beta_binomial_posterior_parameters(counts: np.ndarray) -> None:
    fit = beta_binomial(counts, 1000, a0=2.0, b0=3.0)
    assert fit.n_tot == 80_000
    assert fit.a_n == 2.0 + counts.sum()
    assert fit.b_n == 3.0 + 80_000 - counts.sum()
    assert fit.posterior_mean == pytest.approx(fit.posterior().mean())


def test_beta_binomial_predictive_matches_scipy_and_simulation(counts: np.ndarray) -> None:
    fit = beta_binomial(counts, 1000)
    reference = stats.betabinom(1000, fit.a_n, fit.b_n)
    assert fit.predictive_mean == pytest.approx(reference.mean())
    assert fit.predictive_var == pytest.approx(reference.var())
    rng = np.random.default_rng(20261220)
    p = rng.beta(fit.a_n, fit.b_n, size=400_000)
    x = rng.binomial(fit.n_star, p)
    assert x.mean() == pytest.approx(fit.predictive_mean, rel=5e-3)
    assert x.var() == pytest.approx(fit.predictive_var, rel=2e-2)


def test_beta_table_compares_with_test(counts: np.ndarray) -> None:
    fit = beta_binomial(counts[:60], 1000)
    row = beta_table({"g": (fit, counts[60:])}).loc["g"]
    assert row["teste_var_x"] == pytest.approx(np.var(counts[60:]))
    assert row["pred_media_fracao"] == pytest.approx(row["pred_media_x"] / 1000)
    assert 0 <= row["cobertura_95"] <= 1


@pytest.fixture
def throughput() -> np.ndarray:
    return np.random.default_rng(20261220).gamma(2.0, scale=1 / 0.01, size=120)


def test_gamma_gamma_posterior_parameters(throughput: np.ndarray) -> None:
    fit = gamma_gamma(throughput, a0=2.0, b0=50.0, k=2.0)
    assert fit.a_n == 2.0 + 120 * 2.0
    assert fit.b_n == pytest.approx(50.0 + throughput.sum())
    assert fit.posterior_mean == pytest.approx(fit.posterior().mean())
    assert gamma_gamma(throughput).k == pytest.approx(gamma_mle(throughput).k)


def test_gamma_gamma_predictive_matches_scipy_and_simulation(throughput: np.ndarray) -> None:
    fit = gamma_gamma(throughput)
    reference = stats.betaprime(fit.k, fit.a_n, scale=fit.b_n)
    assert fit.predictive_mean == pytest.approx(reference.mean())
    assert fit.predictive_var == pytest.approx(reference.var())
    rng = np.random.default_rng(20261220)
    beta = rng.gamma(fit.a_n, scale=1 / fit.b_n, size=400_000)
    y = rng.gamma(fit.k, scale=1 / beta)
    assert y.mean() == pytest.approx(fit.predictive_mean, rel=1e-2)
    assert y.var() == pytest.approx(fit.predictive_var, rel=3e-2)


def test_gamma_predictive_moments_need_enough_shape() -> None:
    fit = gamma_gamma(np.array([1.0, 2.0, 3.0]), a0=0.5, b0=1.0, k=0.2)  # a_n = 1.1
    assert fit.predictive_mean > 0
    with pytest.raises(ValueError):
        _ = fit.predictive_var
