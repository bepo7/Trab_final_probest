from pathlib import Path

import numpy as np
import pandas as pd
import pytest


def make_raw(seed: int = 0) -> pd.DataFrame:
    """Small valid raw dataset: one test per (client, server) pair, in the file's units."""
    rng = np.random.default_rng(seed)
    pairs = [(f"client{c:02d}", f"server{s:02d}") for c in range(1, 14) for s in range(1, 8)]
    n = len(pairs)
    return pd.DataFrame(
        {
            "timestamp": [f"2025-08-{1 + i % 28:02d} 12:00:00.000 +0000" for i in range(n)],
            "download_throughput_bps": rng.uniform(1e6, 9e8, n),
            "rtt_download_sec": rng.uniform(0.002, 0.3, n),
            "upload_throughput_bps": rng.uniform(1e6, 9e8, n),
            "rtt_upload_sec": rng.uniform(0.002, 0.3, n),
            "packet_loss_percent": rng.uniform(0, 20, n),
            "client": [c for c, _ in pairs],
            "server": [s for _, s in pairs],
        }
    )


@pytest.fixture
def raw() -> pd.DataFrame:
    return make_raw()


@pytest.fixture
def csv(tmp_path: Path, raw: pd.DataFrame) -> Path:
    path = tmp_path / "data.csv"
    raw.to_csv(path, index=False)
    return path
