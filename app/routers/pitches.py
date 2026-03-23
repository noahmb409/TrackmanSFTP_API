from fastapi import APIRouter, Query, HTTPException
from typing import Optional
from app.sftp import load_csv_into_memory
from app.filters import filter_pitches
from app.paths import (
    list_games_on_date,
    list_available_dates,
)

router = APIRouter()


@router.get("/games")
def get_games_on_date(
    year: int,
    month: int,
    day: int,
    verified_only: bool = Query(True, description="Exclude unverified files"),
):
    """
    List all games available for a specific date.
    Example: /pitches/games?year=2025&month=4&day=15
    """
    try:
        games = list_games_on_date(year, month, day, verified_only=verified_only)
        return {"date": f"{year}-{month:02d}-{day:02d}", "total_games": len(games), "games": games}
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"No data found for {year}-{month:02d}-{day:02d}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/dates")
def get_available_dates(year: int, month: int):
    """
    List all days that have data for a given year and month.
    Example: /pitches/dates?year=2025&month=4
    """
    try:
        dates = list_available_dates(year, month)
        return {"year": year, "month": month, "available_dates": dates}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/load")
def load_and_filter(
    remote_path: Optional[str] = Query(None, description="Full path to a single CSV on the server"),
    year: Optional[int] = Query(None),
    month: Optional[int] = Query(None),
    day: Optional[int] = Query(None),
    venue: Optional[str] = Query(None, description="Partial venue name match"),
    game_number: Optional[int] = Query(None),
    verified_only: bool = Query(True),
    pitcher: Optional[str] = Query(None),
    batter: Optional[str] = Query(None),
    pitch_type: Optional[str] = Query(None, description="e.g. Fastball, Curveball, Slider"),
    inning: Optional[int] = Query(None),
    min_velocity: Optional[float] = Query(None),
    max_velocity: Optional[float] = Query(None),
    limit: int = Query(500, le=5000),
):
    """
    Load Trackman CSV data into memory and return filtered pitch results.

    Option A — single file:  provide remote_path
    Option B — full day:     provide year + month + day (optionally filter by venue / game_number)
    """
    try:
        if remote_path:
            df = load_csv_into_memory(remote_path)

        elif year and month and day:
            import pandas as pd
            import io
            from app.sftp import get_sftp_client

            games = list_games_on_date(year, month, day, verified_only=verified_only)

            if venue:
                games = [g for g in games if venue.lower() in g["venue"].lower()]
            if game_number:
                games = [g for g in games if g["game_number"] == game_number]

            if not games:
                return {"total": 0, "returned": 0, "rows": []}

            ssh, sftp = get_sftp_client()
            try:
                dfs = []
                for game in games:
                    buf = io.BytesIO()
                    sftp.getfo(game["full_path"], buf)
                    buf.seek(0)
                    gdf = pd.read_csv(buf)
                    gdf["_venue"] = game["venue"]
                    gdf["_game_number"] = game["game_number"]
                    gdf["_source_file"] = game["filename"]
                    dfs.append(gdf)
            finally:
                sftp.close()
                ssh.close()

            df = pd.concat(dfs, ignore_index=True) if dfs else pd.DataFrame()

        else:
            raise HTTPException(
                status_code=400,
                detail="Provide either remote_path OR year + month + day"
            )

    except HTTPException:
        raise
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Path not found on SFTP server")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    if df.empty:
        return {"total": 0, "returned": 0, "rows": []}

    df = filter_pitches(
        df,
        pitcher=pitcher,
        batter=batter,
        pitch_type=pitch_type,
        inning=inning,
        min_velocity=min_velocity,
        max_velocity=max_velocity,
    )

    return {
        "total": len(df),
        "returned": min(len(df), limit),
        "rows": df.head(limit).to_dict(orient="records"),
    }