from pathlib import Path

import matplotlib.pyplot as plt
import pytest

from ndt.pipeline import DEFAULT_DATA, Context, main, run


def sample_step(ctx: Context) -> None:
    ctx.save_table(ctx.data.groupby("client", observed=True)["download_mbps"].describe(), "summary")
    fig, ax = plt.subplots()
    ax.hist(ctx.data["download_mbps"])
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
    (out / "tables").mkdir(parents=True)
    (out / "tables" / "stale.csv").write_text("old")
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
    out = tmp_path / "out"
    assert main(["--out", str(out)]) == 0
    assert (out / "tables" / "dataset_counts_client.csv").is_file()


def test_eda_figures_are_created(tmp_path: Path, csv: Path) -> None:
    from ndt.data import VARIABLES

    out = tmp_path / "out"
    run(csv, out)
    expected = {f"eda_hist_{v}.pdf" for v in VARIABLES} | {
        "eda_box_part1.pdf",
        "eda_box_part2.pdf",
        "eda_scatter_rtt_download.pdf",
    }
    created = {p.name for p in (out / "figures").iterdir()}
    assert expected <= created
    assert all((out / "figures" / name).stat().st_size > 0 for name in expected)


def test_refuses_to_delete_a_folder_that_is_not_an_outputs_folder(tmp_path: Path, csv: Path) -> None:
    keep = tmp_path / "notes.txt"
    keep.write_text("work")
    assert main(["--data", str(csv), "--out", str(tmp_path)]) == 1
    assert keep.read_text() == "work"
