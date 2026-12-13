import pandas as pd

from ndt.data import clean
from ndt.groups import PART1, PART2, sizes


def test_sizes_counts_valid_values_per_group(raw: pd.DataFrame) -> None:
    first = PART1[0]
    row_index = raw.index[raw[first.column] == first.name][0]
    raw.loc[row_index, ["upload_throughput_bps", "rtt_upload_sec"]] = [-1.0, -1.0]
    table = sizes(clean(raw)[0])
    assert len(table) == len(PART1) + len(PART2)
    row = table.loc[("Parte 1", first.name)]
    assert row["testes"] == row["download_mbps"] == row["upload_mbps"] + 1
