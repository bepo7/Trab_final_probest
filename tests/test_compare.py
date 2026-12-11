import numpy as np
import pandas as pd
import pytest

from ndt import bayes, groups
from ndt.compare import mle_vs_bayes


@pytest.fixture
def table(raw: pd.DataFrame) -> pd.DataFrame:
    from ndt.data import clean

    return mle_vs_bayes(clean(raw)[0], groups.PART1)


def test_one_row_per_parameter(table: pd.DataFrame) -> None:
    assert len(table) == 2 * 5
    assert set(table.index.get_level_values("modelo")) == {"Normal", "Binomial", "Gamma"}


def test_posterior_mean_is_between_prior_mean_and_training_mle(table: pd.DataFrame) -> None:
    w = table["peso_prior"]
    assert ((w > 0) & (w < 1)).all()
    prior_means = table["parametro"].map(
        {
            "mu": bayes.RTT_PRIOR_MEAN,
            "p": bayes.LOSS_PRIOR_A / (bayes.LOSS_PRIOR_A + bayes.LOSS_PRIOR_B),
            "beta": bayes.THROUGHPUT_PRIOR_A / bayes.THROUGHPUT_PRIOR_B,
        }
    )
    expected = w * prior_means + (1 - w) * table["mle_treino"]
    assert np.allclose(table["media_posterior"], expected, rtol=1e-10)
    assert np.allclose(table["dif_rel"], (table["media_posterior"] - table["mle_treino"]) / table["mle_treino"])
