"""Command line. Step 1: `nsp ingest` and `nsp list`."""

from __future__ import annotations

import logging
from pathlib import Path

import typer
from dotenv import load_dotenv

from nsp.config import load_config, load_sources

app = typer.Typer(add_completion=False, help="Web audio -> speakers -> 30s chunks -> ASR.")

ConfigOpt = typer.Option(Path("configs/default.yaml"), "--config", "-c")
SourcesOpt = typer.Option(Path("sources.yaml"), "--sources", "-s")


def _setup(verbose: bool) -> None:
    load_dotenv()
    logging.basicConfig(
        level=logging.DEBUG if verbose else logging.INFO,
        format="%(asctime)s %(levelname)-7s %(message)s",
        datefmt="%H:%M:%S",
    )


@app.command("ingest")
def ingest_cmd(config: Path = ConfigOpt, sources: Path = SourcesOpt, verbose: bool = False) -> None:
    """Download audio for every source in sources.yaml."""
    from nsp.ingest import ingest

    _setup(verbose)
    cfg = load_config(config)
    total = 0
    for spec in load_sources(sources):
        logging.info("source: %s %s", spec.type, spec.url)
        total += len(ingest(spec, cfg.data_dir))
    typer.echo(f"{total} item(s) ready in {cfg.data_dir / 'raw'}")


@app.command("list")
def list_cmd(config: Path = ConfigOpt) -> None:
    """Show what's been downloaded so far."""
    from nsp.ingest import RawItem

    cfg = load_config(config)
    sidecars = sorted((cfg.data_dir / "raw").glob("*.json"))
    for p in sidecars:
        item = RawItem.load(p)
        mins = (item.extra.get("duration") or 0) / 60
        typer.echo(f"{item.id}  {item.language or '?':4s} {mins:6.1f} min  {item.title}")
    typer.echo(f"{len(sidecars)} item(s)")


if __name__ == "__main__":
    app()
