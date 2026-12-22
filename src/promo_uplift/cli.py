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
