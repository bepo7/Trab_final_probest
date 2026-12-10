import numpy as np
import pytest

from ndt import sensitivity


def test_normal_and_beta_weights_are_n0_over_n0_plus_n() -> None:
    rng = np.random.default_rng(20261220)
    r = rng.normal(40.0, 10.0, size=200)
    strengths = np.array([1.0, 200.0, 2000.0])
    w = strengths / (strengths + len(r))
    assert np.allclose(sensitivity.normal_curve(r, strengths), w * 100.0 + (1 - w) * r.mean())
    counts = rng.binomial(1000, 0.02, size=200)
    p_hat = counts.sum() / (1000 * len(counts))
    assert np.allclose(sensitivity.beta_curve(counts, strengths), w * 0.5 + (1 - w) * p_hat)


def test_gamma_curve_goes_from_mle_to_prior_mean() -> None:
    y = np.random.default_rng(20261220).gamma(2.0, scale=1 / 0.05, size=300)
    curve = sensitivity.gamma_curve(y, np.array([1e-6, 1e8]))
    k_over_mean = sensitivity.bayes.gamma_gamma(y).k / y.mean()
    assert curve[0] == pytest.approx(k_over_mean, rel=1e-6)
    assert curve[1] == pytest.approx(sensitivity.THROUGHPUT_PRIOR_MEAN, rel=1e-4)
