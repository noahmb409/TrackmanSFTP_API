# Trackman Baseball API

A FastAPI service that connects to the Trackman SFTP server, loads pitch/hit tracking CSV data into memory, and exposes filtered REST endpoints.

## Project Structure

```
trackman-api/
├── main.py                  # FastAPI app entry point
├── requirements.txt
├── .env.example             # Copy to .env and fill in credentials
└── app/
    ├── config.py            # Environment-based settings
    ├── sftp.py              # SFTP connection + file loading
    ├── filters.py           # Pitch/hit data filtering logic
    └── routers/
        └── pitches.py       # /pitches API routes
```

## Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure credentials
cp .env.example .env
# Edit .env with your Trackman host, port, username, password

# 3. Run the API
uvicorn main:app --reload
```

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Health check |
| GET | `/pitches/files` | List files on SFTP server |
| GET | `/pitches/load` | Load + filter pitch data |

## Filtering Query Params (`/pitches/load`)

| Param | Type | Example |
|-------|------|---------|
| `remote_path` | string | `/data/game_2024_05_01.csv` |
| `remote_dir` | string | `/data/season_2024` |
| `pitcher` | string | `Smith` |
| `batter` | string | `Jones` |
| `pitch_type` | string | `Fastball` |
| `date` | string | `2024-05-01` |
| `inning` | int | `7` |
| `min_velocity` | float | `90.0` |
| `max_velocity` | float | `95.0` |
| `limit` | int | `500` |

## Notes

- Files are loaded **directly into memory** — no local disk writes
- Multiple CSVs in a directory are merged into one DataFrame automatically
- Column name matching is flexible (handles `Pitcher`, `pitcher`, `PitcherName`, etc.)
- Once you have the Trackman host IP, add it to `.env` as `TRACKMAN_HOST`
