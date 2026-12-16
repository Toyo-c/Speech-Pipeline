from pathlib import Path

import pytest
from pydantic import ValidationError

from nsp.config import SourceSpec, load_config, load_sources
from nsp.ingest import ingest
from nsp.ingest import youtube as yt
from nsp.ingest.common import RawItem, make_id

ROOT = Path(__file__).resolve().parents[1]


def test_make_id_is_stable_and_short():
    a = make_id("yt", "abc123")
    assert a == make_id("yt", "abc123")
    assert a != make_id("yt", "abc124")
    assert a.startswith("yt_") and len(a) == 15


def test_example_sources_are_valid():
    sources = load_sources(ROOT / "sources.example.yaml")
    assert len(sources) == 2
    assert sources[1].max_items == 3


def test_typo_in_type_is_caught():
    with pytest.raises(ValidationError):
        SourceSpec.model_validate({"type": "yotube", "url": "x"})


def test_missing_config_uses_defaults():
    assert load_config(Path("does-not-exist.yaml")).data_dir == Path("data")


def test_youtube_ingest_downloads_then_skips(tmp_path: Path, monkeypatch):
    """Fake yt-dlp so the test runs offline."""
    calls = []

    def fake_list(url, max_items):
        return [{"id": "vid1", "webpage_url": "https://youtu.be/vid1"}]

    def fake_download(video_url, raw_dir, item_id):
        calls.append(video_url)
        path = raw_dir / f"{item_id}.m4a"
        path.write_bytes(b"fake audio")
        return path, {"title": "Test video", "channel": "Chan", "duration": 120}

    monkeypatch.setattr(yt, "list_entries", fake_list)
    monkeypatch.setattr(yt, "download_audio", fake_download)

    spec = SourceSpec(type="youtube", url="https://youtube.com/@chan", language="yo")
    first = ingest(spec, tmp_path)
    second = ingest(spec, tmp_path)

    assert len(calls) == 1  # second run used the saved copy
    assert first[0] == second[0]
    item = RawItem.load(tmp_path / "raw" / f"{first[0].id}.json")
    assert item.path == f"raw/{item.id}.m4a"
    assert item.language == "yo" and item.source_name == "Chan"
