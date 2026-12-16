# naija-speech-pipeline

Turn audio from the web into a speech dataset: **collect → split by speaker → cut into ≤30-second chunks → transcribe**.

Built step by step:

- [x] **Step 1: project setup + YouTube download**
- [ ] Step 2: podcasts, radio, direct links
- [ ] Step 3: standardize audio (16 kHz mono WAV)
- [ ] Step 4: speaker diarization
- [ ] Step 5: chunk into ≤30s single-speaker clips
- [ ] Step 6: ASR transcription
- [ ] Step 7: full pipeline, resume, manifest, stats

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows  (Linux/Mac: source .venv/bin/activate)
pip install -e ".[dev]"
copy sources.example.yaml sources.yaml   # Linux/Mac: cp
```

Put your own links in `sources.yaml`.

## Usage

```bash
nsp ingest      # download audio for everything in sources.yaml
nsp list        # see what you have
```

Audio lands in `data/raw/`, each file with a `.json` next to it recording where it came from. Run `nsp ingest` again and anything already downloaded is skipped.

## Development

```bash
ruff check . && black --check . && mypy src && pytest
```

## Be careful with what you collect

Downloading from YouTube can break its terms of service or copyright. Keep the source links (the `.json` files do this), check licenses before publishing anything, and don't share audio you don't have the rights to.
