import numpy as np
import pytest
from scipy import stats

from ndt.lrt import gamma_k_options, gamma_lrt, normal_lrt, normal_sigma2_options


@pytest.fixture
def samples() -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(20261220)
    return rng.gamma(2.0, scale=1 / 0.02, size=150), rng.gamma(2.0, scale=1 / 0.03, size=90)


def test_gamma_closed_form_equals_full_loglikelihoods(samples) -> None:
    a, b = samples
    k = 2.3
    y = np.concatenate([a, b])
    l0 = stats.gamma(k, scale=y.mean() / k).logpdf(y).sum()  # beta_hat = k / Ybar
    l1 = stats.gamma(k, scale=a.mean() / k).logpdf(a).sum() + stats.gamma(k, scale=b.mean() / k).logpdf(b).sum()
    assert gamma_lrt(a, b, k).w == pytest.approx(-2 * (l0 - l1), rel=1e-9)


def test_gamma_decision_and_p_value(samples) -> None:
    a, b = samples
    result = gamma_lrt(a, b, 2.0)
    assert result.critical == pytest.approx(3.841459, rel=1e-6)
    assert result.p_value == pytest.approx(stats.chi2.sf(result.w, 1))
    assert result.reject == (result.w > result.critical)
    same = gamma_lrt(a, a, 2.0)
    assert same.w == pytest.approx(0.0, abs=1e-9)
    assert not same.reject


def test_gamma_k_options_use_the_mle(samples) -> None:
    a, b = samples
    options = gamma_k_options(a, b)
    assert set(options) == {"conjunto", "A", "B"}
    assert all(k > 0 for k in options.values())


def test_normal_closed_form_equals_full_loglikelihoods() -> None:
    rng = np.random.default_rng(20261221)
    a, b = rng.normal(12.0, 3.0, size=120), rng.normal(15.0, 3.0, size=80)
    sigma2 = 9.5
    y = np.concatenate([a, b])
    sd = np.sqrt(sigma2)
    l0 = stats.norm(y.mean(), sd).logpdf(y).sum()
    l1 = stats.norm(a.mean(), sd).logpdf(a).sum() + stats.norm(b.mean(), sd).logpdf(b).sum()
    assert normal_lrt(a, b, sigma2).w == pytest.approx(-2 * (l0 - l1), rel=1e-9)
    assert normal_lrt(a, a, sigma2).w == pytest.approx(0.0, abs=1e-12)


def test_normal_sigma2_options_use_the_mle() -> None:
    a, b = np.array([1.0, 2.0, 3.0]), np.array([10.0, 12.0])
    options = normal_sigma2_options(a, b)
    assert options["A"] == pytest.approx(a.var())
    assert options["conjunto"] == pytest.approx(np.concatenate([a, b]).var())
