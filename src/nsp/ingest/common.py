"""Pieces every source type shares."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class RawItem:
    """One downloaded audio file, plus a note of where it came from.

    Saved next to the audio as <id>.json (a "sidecar" file). That record
    follows every clip all the way to the final dataset, so you always
    know the source of each piece of audio.
    """

    id: str
    source_type: str
    source_url: str  # what you put in sources.yaml (e.g. a channel)
    item_url: str  # the specific video / episode
    path: str  # audio file, relative to data_dir
    language: str | None = None
    title: str | None = None
    source_name: str | None = None
    tags: list[str] = field(default_factory=list)
    extra: dict[str, Any] = field(default_factory=dict)

    def save(self, raw_dir: Path) -> None:
        (raw_dir / f"{self.id}.json").write_text(json.dumps(asdict(self), indent=2), "utf-8")

    @classmethod
    def load(cls, path: Path) -> RawItem:
        return cls(**json.loads(path.read_text("utf-8")))


def make_id(prefix: str, key: str) -> str:
    """Turn a URL or video id into a short, stable file name.

    Same input -> same id, every time. That's how we know a file is
    already downloaded and can skip it on the next run.
    """
    return f"{prefix}_{hashlib.sha1(key.encode('utf-8')).hexdigest()[:12]}"


def existing(raw_dir: Path, item_id: str) -> RawItem | None:
    """Return the saved record if this item was downloaded before."""
    sidecar = raw_dir / f"{item_id}.json"
    return RawItem.load(sidecar) if sidecar.exists() else None
