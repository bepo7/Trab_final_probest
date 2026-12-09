"""Reproducible pipeline: reads the raw CSV and writes every figure and table to the outputs folder.

Each analysis stage (EDA, MLE, Bayes, LRT) adds a function to ``STEPS``. A step receives a ``Context``
and writes its results only through ``Context.save_table`` and ``Context.save_figure``, which keep
the files byte-identical between runs.
"""

from __future__ import annotations

import argparse
import shutil
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DATA = ROOT / "data" / "raw" / "ndt_tests_corrigido.csv"
DEFAULT_OUTPUTS = ROOT / "outputs"

# Fixed seed for every random split or simulation (see AGENTS.md).
SEED = 20261220


class PipelineError(Exception):
    """Error with a message meant for the person running the pipeline."""


@dataclass(frozen=True)
class Context:
    data: pd.DataFrame
    outputs: Path

    @property
    def tables(self) -> Path:
        return self.outputs / "tables"

    @property
    def figures(self) -> Path:
        return self.outputs / "figures"

    def save_table(self, df: pd.DataFrame, name: str, *, index: bool = True) -> Path:
        """Write ``df`` as CSV to ``tables/<name>.csv``."""
        path = self.tables / f"{name}.csv"
        df.to_csv(path, index=index, float_format="%.6g", lineterminator="\n")
        return path

    def save_figure(self, fig: plt.Figure, name: str) -> Path:
        """Write ``fig`` as PDF to ``figures/<name>.pdf`` without timestamps, then close it."""
        path = self.figures / f"{name}.pdf"
        fig.savefig(path, metadata={"CreationDate": None, "ModDate": None, "Producer": None})
        plt.close(fig)
        return path


Step = Callable[[Context], None]

# Analysis steps, in execution order. Later issues append their functions here.
STEPS: list[Step] = []


def load_raw(path: Path) -> pd.DataFrame:
    if not path.is_file():
        raise PipelineError(
            f"CSV não encontrado em {path}. Coloque o arquivo do enunciado em data/raw/ndt_tests_corrigido.csv "
            "ou passe outro caminho com --data."
        )
    return pd.read_csv(path)


def reset_outputs(outputs: Path) -> None:
    if outputs.exists():
        shutil.rmtree(outputs)
    (outputs / "tables").mkdir(parents=True)
    (outputs / "figures").mkdir(parents=True)


def run(data_path: Path = DEFAULT_DATA, outputs: Path = DEFAULT_OUTPUTS, steps: list[Step] | None = None) -> Context:
    """Run every step from scratch: recreate ``outputs`` and write all results into it."""
    data = load_raw(data_path)
    reset_outputs(outputs)
    ctx = Context(data=data, outputs=outputs)
    for step in STEPS if steps is None else steps:
        step(ctx)
    return ctx


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Roda a análise completa e grava figuras e tabelas.")
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA, help="CSV de entrada")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUTPUTS, help="pasta de saídas (recriada do zero)")
    args = parser.parse_args(argv)
    try:
        ctx = run(args.data, args.out)
    except PipelineError as err:
        print(f"erro: {err}", file=sys.stderr)
        return 1
    n_files = sum(1 for p in ctx.outputs.rglob("*") if p.is_file())
    print(f"{len(ctx.data)} linhas lidas; {n_files} arquivos gravados em {ctx.outputs}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
