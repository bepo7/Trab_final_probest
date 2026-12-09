import numpy as np
import pandas as pd
import pytest

from ndt.data import VARIABLES, DatasetError, clean, counts_by


def test_converts_to_working_units(raw: pd.DataFrame) -> None:
    raw.loc[0, ["download_throughput_bps", "rtt_download_sec", "packet_loss_percent"]] = [250_000_000.0, 0.012, 2.5]
    df, _ = clean(raw)
    assert df.loc[0, "download_mbps"] == pytest.approx(250.0)
    assert df.loc[0, "rtt_download_ms"] == pytest.approx(12.0)
    assert df.loc[0, "loss_fraction"] == pytest.approx(0.025)
    assert isinstance(df["timestamp"].dtype, pd.DatetimeTZDtype)
    assert df["client"].dtype == "category"


def test_sentinels_become_missing_and_are_counted(raw: pd.DataFrame) -> None:
    raw.loc[0, ["download_throughput_bps", "rtt_download_sec", "packet_loss_percent"]] = [-1.0, -0.001, -1.0]
    raw.loc[1, ["upload_throughput_bps", "rtt_upload_sec"]] = [-1.0, -1.0]
    df, report = clean(raw)
    assert len(df) == len(raw) and report.n_rows_dropped == 0
    assert np.isnan(df.loc[0, "download_mbps"]) and np.isnan(df.loc[0, "loss_fraction"])
    assert not np.isnan(df.loc[0, "upload_mbps"])
    assert report.n_rows_with_sentinel == 2
    assert report.sentinels == {
        "download_mbps": 1,
        "upload_mbps": 1,
        "rtt_download_ms": 1,
        "rtt_upload_ms": 1,
        "loss_fraction": 1,
    }


@pytest.mark.parametrize(
    ("column", "value", "message"),
    [
        ("download_throughput_bps", -5.0, "download_mbps"),
        ("rtt_upload_sec", 0.0, "rtt_upload_ms"),
        ("packet_loss_percent", 150.0, "loss_fraction"),
    ],
)
def test_out_of_domain_value_fails(raw: pd.DataFrame, column: str, value: float, message: str) -> None:
    raw.loc[3, column] = value
    with pytest.raises(DatasetError, match=f"fora do domínio em {message}"):
        clean(raw)


def test_null_fails(raw: pd.DataFrame) -> None:
    raw.loc[0, "server"] = None
    with pytest.raises(DatasetError, match="nulos"):
        clean(raw)


def test_wrong_number_of_clients_fails(raw: pd.DataFrame) -> None:
    with pytest.raises(DatasetError, match="esperados 13 clientes, encontrados 12"):
        clean(raw[raw["client"] != "client13"])


def test_counts_by_client(raw: pd.DataFrame) -> None:
    raw.loc[0, "upload_throughput_bps"] = -1.0
    table = counts_by(clean(raw)[0], "client")
    assert len(table) == 13 and table["testes"].sum() == len(raw)
    assert table.loc["client01", "validos_upload_mbps"] == 6
    assert {f"validos_{v}" for v in VARIABLES} <= set(table.columns)
