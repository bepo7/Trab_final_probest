import numpy as np
import pandas as pd
import pytest
from scipy import stats

from ndt.models import N_PACKETS, evidence_row, loss_counts


def test_loss_counts_round_and_drop_missing() -> None:
    fractions = pd.Series([0.0, 0.0004, 0.0005, 0.0125, 0.05336, np.nan])
    assert loss_counts(fractions, 1000).tolist() == [0, 0, 1, 13, 53]
    assert N_PACKETS == 1000


def test_gamma_skewness_implied_by_moments() -> None:
    x = stats.gamma.rvs(3.0, scale=10.0, size=200_000, random_state=1)
    row = evidence_row(x, "Gamma")
    assert row["assimetria_modelo"] == pytest.approx(2 / np.sqrt(3.0), rel=0.02)
    assert row["assimetria_obs"] == pytest.approx(row["assimetria_modelo"], rel=0.05)


def test_binomial_counts_have_dispersion_close_to_one() -> None:
    counts = stats.binom.rvs(N_PACKETS, 0.02, size=50_000, random_state=2)
    row = evidence_row(counts, "Binomial")
    assert row["indice_dispersao"] == pytest.approx(1.0, abs=0.03)
    assert row["fracao_zeros"] == pytest.approx(0.98**N_PACKETS, abs=1e-3)


def test_normal_mass_below_zero() -> None:
    row = evidence_row(np.array([-1.0, 1.0, 3.0, 5.0]), "Normal")
    x = np.array([-1.0, 1.0, 3.0, 5.0])
    assert row["massa_abaixo_de_zero"] == pytest.approx(stats.norm.cdf(0, x.mean(), x.std()))
