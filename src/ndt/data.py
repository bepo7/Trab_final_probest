"""Load the raw NDT CSV, validate it and convert it to working units.

Working units: throughput in Mbps (file: bps), RTT in ms (file: s), loss as a fraction in [0, 1] (file: percent).
The file marks a failed direction of a test with the sentinels -1 (and -0.001 s in the download RTT).
Those values become NaN in the affected variables only; the rest of the row is kept. Every other value
outside the domain stops the load with ``DatasetError``.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

# raw column -> (working column, factor applied to the raw value)
UNITS: dict[str, tuple[str, float]] = {
    "download_throughput_bps": ("download_mbps", 1e-6),
    "upload_throughput_bps": ("upload_mbps", 1e-6),
    "rtt_download_sec": ("rtt_download_ms", 1e3),
    "rtt_upload_sec": ("rtt_upload_ms", 1e3),
    "packet_loss_percent": ("loss_fraction", 1e-2),
}
VARIABLES: list[str] = [new for new, _ in UNITS.values()]
THROUGHPUT = ("download_mbps", "upload_mbps")
RTT = ("rtt_download_ms", "rtt_upload_ms")
RAW_COLUMNS: list[str] = ["timestamp", *UNITS, "client", "server"]
SENTINELS: tuple[float, ...] = (-1.0, -0.001)
N_CLIENTS = 13
N_SERVERS = 7


class DatasetError(Exception):
    """The dataset is missing or violates the expected schema or domain."""


@dataclass(frozen=True)
class CleaningReport:
    n_rows_raw: int
    n_rows_dropped: int
    sentinels: dict[str, int]  # working column -> values set to NaN
    n_rows_with_sentinel: int

    def as_table(self) -> pd.DataFrame:
        rows = [
            ("linhas no arquivo", self.n_rows_raw),
            ("linhas descartadas", self.n_rows_dropped),
            ("linhas com algum valor sentinela", self.n_rows_with_sentinel),
            *((f"sentinelas → ausente: {col}", n) for col, n in self.sentinels.items()),
        ]
        return pd.DataFrame(rows, columns=["item", "contagem"]).set_index("item")


def load(path: Path, *, n_clients: int = N_CLIENTS, n_servers: int = N_SERVERS) -> tuple[pd.DataFrame, CleaningReport]:
    """Read ``path`` and return the validated data in working units, plus what cleaning changed."""
    if not path.is_file():
        raise DatasetError(
            f"CSV não encontrado em {path}. Coloque o arquivo do enunciado em data/raw/ndt_tests_corrigido.csv "
            "ou passe outro caminho com --data."
        )
    raw = pd.read_csv(path)
    return clean(raw, n_clients=n_clients, n_servers=n_servers)


def clean(
    raw: pd.DataFrame, *, n_clients: int = N_CLIENTS, n_servers: int = N_SERVERS
) -> tuple[pd.DataFrame, CleaningReport]:
    missing_cols = [c for c in RAW_COLUMNS if c not in raw.columns]
    if missing_cols:
        raise DatasetError(f"colunas ausentes no CSV: {missing_cols}")
    nulls = raw[RAW_COLUMNS].isna().sum()
    if nulls.any():
        raise DatasetError(f"valores nulos no CSV: {nulls[nulls > 0].to_dict()}")

    df = pd.DataFrame(index=raw.index)
    try:
        df["timestamp"] = pd.to_datetime(raw["timestamp"], format="%Y-%m-%d %H:%M:%S.%f %z", utc=True)
    except ValueError as err:
        raise DatasetError(f"timestamp em formato inesperado: {err}") from err

    sentinel_mask = pd.DataFrame(False, index=raw.index, columns=VARIABLES)
    for raw_col, (col, factor) in UNITS.items():
        values = raw[raw_col].astype(float)
        is_sentinel = values.isin(SENTINELS)
        sentinel_mask[col] = is_sentinel
        df[col] = values.where(~is_sentinel) * factor

    _check_domain(df)

    for col in ("client", "server"):
        df[col] = raw[col].astype("category")
    found = {"clientes": (df["client"].nunique(), n_clients), "servidores": (df["server"].nunique(), n_servers)}
    for name, (got, expected) in found.items():
        if got != expected:
            raise DatasetError(f"esperados {expected} {name}, encontrados {got}")

    report = CleaningReport(
        n_rows_raw=len(raw),
        n_rows_dropped=0,
        sentinels={col: int(n) for col, n in sentinel_mask.sum().items()},
        n_rows_with_sentinel=int(sentinel_mask.any(axis=1).sum()),
    )
    return df, report


def _check_domain(df: pd.DataFrame) -> None:
    rules = {
        "download_mbps": lambda v: v > 0,
        "upload_mbps": lambda v: v > 0,
        "rtt_download_ms": lambda v: v > 0,
        "rtt_upload_ms": lambda v: v > 0,
        "loss_fraction": lambda v: (v >= 0) & (v <= 1),
    }
    for col, ok in rules.items():
        values = df[col].dropna()
        bad = values[~ok(values) | ~np.isfinite(values)]
        if len(bad):
            raise DatasetError(
                f"{len(bad)} valor(es) fora do domínio em {col} (linhas {list(bad.index[:5])}, ex.: {bad.iloc[0]:g})"
            )


def counts_by(df: pd.DataFrame, group: str) -> pd.DataFrame:
    """Tests per ``group`` (client or server), with share of the total and valid values per variable."""
    grouped = df.groupby(group, observed=True)
    table = grouped.size().to_frame("testes")
    table["fracao_do_total"] = table["testes"] / len(df)
    table = table.join(grouped[VARIABLES].count().add_prefix("validos_"))
    return table


def summary(df: pd.DataFrame) -> pd.DataFrame:
    """Collection period and size of the dataset."""
    rows = [
        ("testes", len(df)),
        ("clientes", df["client"].nunique()),
        ("servidores", df["server"].nunique()),
        ("inicio (UTC)", df["timestamp"].min().isoformat()),
        ("fim (UTC)", df["timestamp"].max().isoformat()),
    ]
    return pd.DataFrame(rows, columns=["item", "valor"]).set_index("item")
