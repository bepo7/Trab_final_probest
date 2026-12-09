from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import pytest

from ndt.pipeline import DEFAULT_DATA, Context, main, run


@pytest.fixture
def csv(tmp_path: Path) -> Path:
    path = tmp_path / "data.csv"
    pd.DataFrame({"x": [1.0, 2.5, 4.0], "g": ["a", "b", "a"]}).to_csv(path, index=False)
    return path


def sample_step(ctx: Context) -> None:
    ctx.save_table(ctx.data.groupby("g")["x"].describe(), "summary")
    fig, ax = plt.subplots()
    ax.hist(ctx.data["x"])
    ctx.save_figure(fig, "hist")


def snapshot(folder: Path) -> dict[str, bytes]:
    return {str(p.relative_to(folder)): p.read_bytes() for p in sorted(folder.rglob("*")) if p.is_file()}


def test_missing_csv_fails_with_clear_message(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    missing = tmp_path / "nope.csv"
    assert main(["--data", str(missing), "--out", str(tmp_path / "out")]) == 1
    err = capsys.readouterr().err
    assert "CSV não encontrado" in err and str(missing) in err
    assert not (tmp_path / "out").exists()


def test_outputs_are_recreated_from_scratch(tmp_path: Path, csv: Path) -> None:
    out = tmp_path / "out"
    out.mkdir()
    (out / "stale.txt").write_text("old")
    run(csv, out, steps=[sample_step])
    assert set(snapshot(out)) == {"tables/summary.csv", "figures/hist.pdf"}


def test_two_runs_give_identical_outputs(tmp_path: Path, csv: Path) -> None:
    out = tmp_path / "out"
    run(csv, out, steps=[sample_step])
    first = snapshot(out)
    run(csv, out, steps=[sample_step])
    assert snapshot(out) == first


@pytest.mark.skipif(not DEFAULT_DATA.is_file(), reason="dataset ausente")
def test_full_pipeline_runs_on_real_data(tmp_path: Path) -> None:
    assert main(["--out", str(tmp_path / "out")]) == 0
