"""Settings for the pipeline and the list of sources, read from YAML files.

pydantic checks the YAML for us: a typo like `type: yotube` fails early
with a clear message instead of breaking halfway through a run.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, Field


class PipelineConfig(BaseModel):
    # Where all output goes. Later steps add more settings here.
    data_dir: Path = Path("data")


# Step 1 supports YouTube only. Step 2 adds "podcast", "radio" and "url".
SourceType = Literal["youtube"]


class SourceSpec(BaseModel):
    """One entry in sources.yaml."""

    type: SourceType
    url: str
    language: str | None = None  # yo, ig, ha, pcm, en ...
    name: str | None = None
    max_items: int | None = None  # for playlists / channels
    tags: list[str] = Field(default_factory=list)


def _read_yaml(path: Path) -> dict[str, Any]:
    with Path(path).open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    if not isinstance(data, dict):
        raise ValueError(f"{path} must contain a YAML mapping")
    return data


def load_config(path: Path | None) -> PipelineConfig:
    if path is None or not Path(path).exists():
        return PipelineConfig()
    return PipelineConfig.model_validate(_read_yaml(path))


def load_sources(path: Path) -> list[SourceSpec]:
    data = _read_yaml(path)
    return [SourceSpec.model_validate(s) for s in data.get("sources", [])]
