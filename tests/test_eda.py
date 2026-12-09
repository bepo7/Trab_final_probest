import numpy as np
import pandas as pd
import pytest

from ndt.data import VARIABLES, clean
from ndt.eda import INFO, TOTAL, q_name, stats_table, to_latex


@pytest.fixture
def data(raw: pd.DataFrame) -> pd.DataFrame:
    raw.loc[0, ["download_throughput_bps", "rtt_download_sec", "packet_loss_percent"]] = [-1.0, -0.001, -1.0]
    return clean(raw)[0]


def test_group_matches_direct_numpy(data: pd.DataFrame) -> None:
    table = stats_table(data, "download_mbps")
    x = data.loc[data["client"] == "client01", "download_mbps"].dropna().to_numpy()
    row = table.loc[("Clientes", "client01")]
    assert row["n"] == len(x) == 6
    assert row["media"] == pytest.approx(x.mean())
    assert row["mediana"] == pytest.approx(np.median(x))
    assert row["variancia"] == pytest.approx(np.sum((x - x.mean()) ** 2) / (len(x) - 1))
    assert row["desvio_padrao"] == pytest.approx(np.std(x, ddof=1))
    for q in INFO["download_mbps"].quantiles:
        assert row[q_name(q)] == pytest.approx(np.quantile(x, q))


def test_table_has_every_group_and_total(data: pd.DataFrame) -> None:
    table = stats_table(data, "rtt_upload_ms")
    assert len(table) == 13 + 7 + 1
    assert table.loc[(TOTAL, TOTAL), "n"] == len(data)


@pytest.mark.parametrize("variable", VARIABLES)
def test_latex_has_one_row_per_group(data: pd.DataFrame, variable: str) -> None:
    tex = to_latex(stats_table(data, variable), variable)
    assert tex.count("\\texttt{client") == 13 and tex.count("\\texttt{server") == 7
    assert "\\textbf{Total}" in tex and "." not in tex.split("\\midrule", 1)[1].replace("\\,", "")
