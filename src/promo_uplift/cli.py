"""`promo` command line."""

from __future__ import annotations

import hashlib
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Annotated

import typer
from yaml import YAMLError

app = typer.Typer(no_args_is_help=True, add_completion=False)

ConfigOpt = Annotated[Path, typer.Option("--config", "-c", help="Study config YAML.")]
OverrideOpt = Annotated[
    list[str] | None, typer.Option("--override", "-o", help="key.path=value, repeatable.")
]


@contextmanager
def _clean_errors() -> Iterator[None]:
    """Problems with the config or the data end in one line, not a traceback."""
    try:
        yield
    except (ValueError, KeyError, OSError, YAMLError) as e:
        typer.echo(f"error: {e.args[0] if isinstance(e, KeyError) else e}", err=True)
        raise typer.Exit(1) from e


@app.callback()
def main() -> None:
    """Did the campaign work, and who should get the next one?"""


@app.command()
def data(
    out: Annotated[Path, typer.Option(help="Where the CSV goes.")] = Path("data/raw/hillstrom.csv"),
) -> None:
    """Download the Hillstrom experiment; a file with the wrong hash is refused."""
    import pandas as pd
    from causalkit.data.loaders import HILLSTROM_ROWS, HILLSTROM_SOURCES, fetch_hillstrom

    with _clean_errors():
        path = fetch_hillstrom(out)
        sha = hashlib.sha256(path.read_bytes()).hexdigest()
        rows = len(pd.read_csv(path))
        if rows != HILLSTROM_ROWS:
            raise ValueError(f"expected {HILLSTROM_ROWS} rows, found {rows}")
    source = next(url for url, _, csv_hash in HILLSTROM_SOURCES if csv_hash == sha)
    typer.echo(f"{path}: {rows:,} rows, sha256 {sha}\nsource {source}")


@app.command()
def sample(
    out: Annotated[Path, typer.Option(help="CSV to write.")] = Path("data/sample/hillstrom.csv"),
) -> None:
    """Rebuild the committed synthetic sample."""
    from promo_uplift.sample import make_sample

    out.parent.mkdir(parents=True, exist_ok=True)
    make_sample().to_csv(out, index=False)
    typer.echo(f"wrote {out}")


def _load(config: Path, override: list[str] | None):
    from causalkit.config import parse_overrides

    from promo_uplift.study import load_study

    study = load_study(config, parse_overrides(override))
    return study, study.load()


@app.command()
def ab(config: ConfigOpt, override: OverrideOpt = None) -> None:
    """Part A: what each email changed, with checks on the test itself."""
    from promo_uplift.ab import analyse_ab
    from promo_uplift.report import render_ab, write

    with _clean_errors():
        study, customers = _load(config, override)
        result = analyse_ab(customers)
        typer.echo(write(study.folder, "ab", result, render_ab(study.name, result)))


@app.command()
def uplift(config: ConfigOpt, override: OverrideOpt = None) -> None:
    """Part A: whom each email moves, and which plan earns most."""
    from promo_uplift.report import render_uplift, write
    from promo_uplift.targeting import evaluate_targeting, repeat_splits
    from promo_uplift.uplift import evaluate_uplift, fit_split

    with _clean_errors():
        study, customers = _load(config, override)
        split = fit_split(customers, study.seed)
        result = {"uplift": evaluate_uplift(split), "targeting": evaluate_targeting(split)}
        if study.splits:
            result["repeats"] = repeat_splits(customers, study.splits)
        typer.echo(write(study.folder, "uplift", result, render_uplift(study.name, result)))


@app.command()
def observational(
    configs: Annotated[list[Path], typer.Argument(help="Scenario configs.")],
    seeds: Annotated[int, typer.Option(min=2, help="Simulated campaigns per scenario.")] = 100,
    out: Annotated[Path, typer.Option(help="Results folder.")] = Path("reports/hillstrom"),
    override: OverrideOpt = None,
) -> None:
    """Part B: estimators on a campaign that was not randomised, against the known truth."""
    from causalkit.config import parse_overrides

    from promo_uplift.observational import run_scenarios
    from promo_uplift.report import render_observational, write

    with _clean_errors():
        result = run_scenarios(configs, seeds, parse_overrides(override))
        typer.echo(write(out, "observational", result, render_observational(result)))


ResultsOpt = Annotated[Path, typer.Option(help="Folder with the JSON of all three parts.")]


@app.command("memo-numbers")
def memo_numbers(
    results: ResultsOpt = Path("reports/hillstrom"),
    memo: Annotated[Path, typer.Option(help="Memo to check.")] = Path("docs/MEMO.md"),
) -> None:
    """Print the numbers the memo quotes; fails when the memo says something else."""
    from promo_uplift.memo import memo_numbers as collect
    from promo_uplift.memo import missing_from

    with _clean_errors():
        numbers = collect(results)
        missing = missing_from(memo.read_text(), numbers)
    for name, value in numbers.items():
        typer.echo(f"{'MISSING' if name in missing else 'ok':<8} {name:<36} {value}")
    if missing:
        raise typer.Exit(1)


@app.command()
def figures(
    results: ResultsOpt = Path("reports/hillstrom"),
    out: Annotated[Path, typer.Option(help="Image folder.")] = Path("docs/images"),
) -> None:
    """Redraw the README's figures (needs the `figures` extra)."""
    with _clean_errors():
        try:
            from promo_uplift.figures import draw
        except ImportError as e:
            raise ValueError("figures need matplotlib: uv sync --extra figures") from e
        for path in draw(results, out):
            typer.echo(f"wrote {path}")
