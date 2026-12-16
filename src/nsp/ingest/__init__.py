"""Ingest = get audio onto disk. One function per source type."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from nsp.config import SourceSpec
from nsp.ingest.common import RawItem
from nsp.ingest.youtube import ingest_youtube

IngestFn = Callable[[SourceSpec, Path, Path], list[RawItem]]

# Step 2 adds podcast, radio and url here.
INGESTERS: dict[str, IngestFn] = {
    "youtube": ingest_youtube,
}


def ingest(spec: SourceSpec, data_dir: Path) -> list[RawItem]:
    raw_dir = data_dir / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    return INGESTERS[spec.type](spec, raw_dir, data_dir)


__all__ = ["RawItem", "ingest", "INGESTERS"]
