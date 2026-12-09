import pandas as pd

from ndt.data import clean
from ndt.groups import PART1, PART2, Group, sizes


def test_select_keeps_only_the_group(raw: pd.DataFrame) -> None:
    df = clean(raw)[0]
    selected = Group("server", "server04").select(df)
    assert len(selected) == 13 and set(selected["server"]) == {"server04"}


def test_sizes_counts_valid_values_per_group(raw: pd.DataFrame) -> None:
    first = PART1[0]
    row_index = raw.index[raw[first.column] == first.name][0]
    raw.loc[row_index, ["upload_throughput_bps", "rtt_upload_sec"]] = [-1.0, -1.0]
    table = sizes(clean(raw)[0])
    assert len(table) == len(PART1) + len(PART2)
    row = table.loc[("Parte 1", first.name)]
    assert row["testes"] == row["download_mbps"] == row["upload_mbps"] + 1
