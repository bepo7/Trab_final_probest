import pandas as pd
import pytest

from ndt.split import TRAIN_FRACTION, chronological_split


@pytest.fixture
def data() -> pd.DataFrame:
    times = pd.date_range("2025-08-01", periods=101, freq="h", tz="UTC")
    shuffled = pd.Series(times).sample(frac=1, random_state=0).to_numpy()
    return pd.DataFrame({"timestamp": shuffled, "x": range(101)})


def test_train_and_test_partition_the_group(data: pd.DataFrame) -> None:
    train, test = chronological_split(data)
    assert set(train.index).isdisjoint(test.index)
    assert set(train.index) | set(test.index) == set(data.index)
    assert len(train) == round(TRAIN_FRACTION * len(data)) == 71
    assert len(test) / len(data) == pytest.approx(0.3, abs=0.01)


def test_test_period_comes_after_training(data: pd.DataFrame) -> None:
    train, test = chronological_split(data)
    assert train["timestamp"].max() < test["timestamp"].min()


def test_split_is_deterministic_with_ties(data: pd.DataFrame) -> None:
    data["timestamp"] = data["timestamp"].min()  # every timestamp tied
    first = chronological_split(data)
    second = chronological_split(data.copy())
    assert first[0].index.equals(second[0].index)
    assert list(first[0].index) == list(data.index[:71])
