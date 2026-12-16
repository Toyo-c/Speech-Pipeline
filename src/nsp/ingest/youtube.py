"""Download audio from YouTube: single videos, playlists or whole channels.

Two passes:
  1. list what's at the URL (one video, or the videos in a playlist/channel)
     without downloading anything
  2. download the audio of each one we don't already have
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

from nsp.config import SourceSpec
from nsp.ingest.common import RawItem, existing, make_id

log = logging.getLogger(__name__)


def list_entries(url: str, max_items: int | None) -> list[dict[str, Any]]:
    """What's at this URL? Returns basic info per video, downloads nothing."""
    import yt_dlp

    opts: dict[str, Any] = {"quiet": True, "extract_flat": "in_playlist", "skip_download": True}
    if max_items:
        opts["playlistend"] = max_items
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=False)
    if info is None:
        return []
    if "entries" in info:  # playlist or channel
        entries = [e for e in (info.get("entries") or []) if e]
        return entries[:max_items] if max_items else entries
    return [info]  # single video


def download_audio(video_url: str, raw_dir: Path, item_id: str) -> tuple[Path, dict[str, Any]]:
    """Download the best audio-only stream (no video, so it's much smaller)."""
    import yt_dlp

    opts = {
        "quiet": True,
        "noplaylist": True,
        "format": "bestaudio/best",
        "outtmpl": str(raw_dir / f"{item_id}.%(ext)s"),
        "retries": 3,
    }
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(video_url, download=True)
        return Path(ydl.prepare_filename(info)), info


def ingest_youtube(spec: SourceSpec, raw_dir: Path, data_dir: Path) -> list[RawItem]:
    items: list[RawItem] = []
    for entry in list_entries(spec.url, spec.max_items):
        video_url = entry.get("webpage_url") or entry.get("url") or spec.url
        item_id = make_id("yt", str(entry.get("id") or video_url))

        if (cached := existing(raw_dir, item_id)) is not None:
            log.info("skip (already have) %s", cached.title)
            items.append(cached)
            continue

        try:
            path, info = download_audio(video_url, raw_dir, item_id)
        except Exception as exc:  # one bad video shouldn't stop the rest
            log.warning("failed %s: %s", video_url, exc)
            continue

        item = RawItem(
            id=item_id,
            source_type="youtube",
            source_url=spec.url,
            item_url=video_url,
            path=path.relative_to(data_dir).as_posix(),
            language=spec.language,
            title=info.get("title"),
            source_name=spec.name or info.get("channel") or info.get("uploader"),
            tags=spec.tags,
            extra={
                "duration": info.get("duration"),
                "upload_date": info.get("upload_date"),
                "license": info.get("license"),
            },
        )
        item.save(raw_dir)  # written last: if this exists, the download finished
        items.append(item)
        log.info("downloaded %s (%s)", item.title, item_id)
    return items
