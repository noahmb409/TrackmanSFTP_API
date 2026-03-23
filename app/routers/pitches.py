from fastapi import APIRouter, Query, HTTPException
from typing import Optional
from app.sftp import load_csv_into_memory, load_all_csvs_from_dir, list_remote_files
from app.filters import filter_pitches
from app.config import settings

router = APIRouter()


@router.get("/files")
def list_files(remote_dir: Optional[str] = None):
    """
    List all files available in a remote Trackman directory.
    Defaults to the configured TRACKMAN_REMOTE_DIR.
    """
    try:
        target_dir = remote_dir or settings.TRACKMAN_REMOTE_DIR
        files = list_remote_files(target_dir)
        return {"directory": target_dir, "files": files}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"SFTP error: {str(e)}")


@router.get("/load")
def load_and_filter(
    remote_path: Optional[str] = Query(None, description="Path to a single CSV file on the server"),
    remote_dir: Optional[str] = Query(None, description="Directory to load all CSVs from"),
    pitcher: Optional[str] = Query(None),
    batter: Optional[str] = Query(None),
    pitch_type: Optional[str] = Query(None, description="e.g. Fastball, Curveball, Slider"),
    date: Optional[str] = Query(None, description="Format: YYYY-MM-DD"),
    inning: Optional[int] = Query(None),
    min_velocity: Optional[float] = Query(None),
    max_velocity: Optional[float] = Query(None),
    limit: int = Query(500, le=5000, description="Max rows to return"),
):
    """
    Load Trackman CSV data from SFTP into memory and return filtered results.

    Provide either:
    - `remote_path` for a single file, OR
    - `remote_dir` to load and merge all CSVs in a directory
    """
    if not remote_path and not remote_dir:
        remote_dir = settings.TRACKMAN_REMOTE_DIR

    try:
        if remote_path:
            df = load_csv_into_memory(remote_path)
        else:
            df = load_all_csvs_from_dir(remote_dir)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to load data: {str(e)}")

    if df.empty:
        return {"total": 0, "rows": []}

    df = filter_pitches(
        df,
        pitcher=pitcher,
        batter=batter,
        pitch_type=pitch_type,
        date=date,
        inning=inning,
        min_velocity=min_velocity,
        max_velocity=max_velocity,
    )

    return {
        "total": len(df),
        "returned": min(len(df), limit),
        "rows": df.head(limit).to_dict(orient="records"),
    }
