import numpy as np
import pytest
from scipy import stats

from ndt.lrt import gamma_k_options, gamma_lrt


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
