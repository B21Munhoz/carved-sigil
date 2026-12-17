# Carved Sigil

API-first prototype for cataloging carved sigils and matching their vector representations.

## Current scope (0.1.0)

- Create and list symbols.
- Register symbol variants with versioned vector payloads (`format_version`).
- Persist the catalog in SQLite.
- Rank variants using a deterministic, symmetric Chamfer distance over normalized point clouds. Results are candidates for review, not automatic confirmations.
- Expose the API through FastAPI / OpenAPI.

## Important limitations

This is a deliberately small baseline, not a finished image-recognition system.

- Recognition currently accepts a **vector representation**, not a photograph.
- Image upload, image normalization, segmentation and automatic raster-to-vector conversion are not implemented yet.
- The matcher compensates for translation and scale, but not rotation, perspective or stroke topology.
- The similarity value is a ranking score, not a probability or calibrated confidence.
- The current SQLite repository is suitable for local development; PostgreSQL can replace it behind the repository boundary later.

The first technical risk to investigate is the quality of raster-to-vector extraction from real carved-wood photographs. Do not treat the current matcher as evidence that this problem is solved.

## Requirements

- Python 3.12+

## Setup (Windows PowerShell)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

## Run

```powershell
uvicorn carved_sigil.main:app --reload
```

Open the interactive API documentation at `http://127.0.0.1:8000/docs`.

The SQLite database is created at `var/carved_sigil.sqlite3` by default. Override it with the `CARVED_SIGIL_DB` environment variable only after wiring a custom repository in a deployment entrypoint; environment-based configuration is not yet included in this prototype.

## Test

```powershell
pytest
```

## Example vector payload

```json
{
  "format_version": 1,
  "strokes": [
    [
      {"x": 0.0, "y": 0.0},
      {"x": 1.0, "y": 0.0},
      {"x": 1.0, "y": 1.0}
    ]
  ]
}
```

## Suggested next milestones

1. Add reference samples and physical executions as separate catalog concepts.
2. Add image ingestion and local artifact storage, preserving originals.
3. Build a small, manually labeled photo dataset of carved examples.
4. Prototype preprocessing, segmentation and raster-to-vector extraction as isolated experiments.
5. Compare vectorization approaches against the same evaluation set before selecting one.
6. Add rotation/perspective handling and evaluate false positives / no-match behavior.

## Project structure

```text
src/carved_sigil/
├── api/           # HTTP routes and request/response schemas
├── catalog/       # Catalog persistence
├── domain/        # Domain entities and vector representation
├── recognition/   # Deterministic geometric matching
└── main.py        # ASGI entrypoint

tests/             # Unit and API integration tests
```
