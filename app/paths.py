"""
Helpers for navigating the Trackman SFTP directory structure:
    /v3/{year}/{month}/{day}/CSV/{YYYYMMDD}-{VenueName}-{GameNumber}.csv
"""

from datetime import date, datetime
from typing import Optional
from app.sftp import get_sftp_client


def build_day_path(year: int, month: int, day: int) -> str:
    """Build the CSV directory path for a given date."""
    return f"/v3/{year}/{month:02d}/{day:02d}/CSV"


def build_date_path(d: date) -> str:
    """Build the CSV directory path from a date object."""
    return build_day_path(d.year, d.month, d.day)


def list_games_on_date(year: int, month: int, day: int, verified_only: bool = True) -> list[dict]:
    """
    List all games available for a given date.
    Returns a list of dicts with filename, venue, game_number, and verified status.

    Args:
        verified_only: If True, excludes _unverified and _playerpositioning_FHC files.
    """
    path = build_day_path(year, month, day)
    ssh, sftp = get_sftp_client()
    try:
        files = sftp.listdir(path)
    finally:
        sftp.close()
        ssh.close()

    games = []
    for filename in files:
        if not filename.endswith(".csv"):
            continue

        is_unverified = "_unverified" in filename
        is_positioning = "_playerpositioning_FHC" in filename

        if verified_only and (is_unverified or is_positioning):
            continue

        parsed = parse_filename(filename)
        if parsed:
            games.append({
                "filename": filename,
                "full_path": f"{path}/{filename}",
                **parsed,
                "verified": not is_unverified,
                "is_positioning_file": is_positioning,
            })

    return games


def parse_filename(filename: str) -> Optional[dict]:
    """
    Parse a Trackman CSV filename into its components.
    Pattern: {YYYYMMDD}-{VenueName}-{GameNumber}[_unverified][_playerpositioning_FHC].csv

    Returns dict with date_str, venue, game_number or None if unparseable.
    """
    name = filename.replace(".csv", "")
    for suffix in ["_unverified_playerpositioning_FHC", "_unverified"]:
        name = name.replace(suffix, "")

    parts = name.split("-", 2)
    if len(parts) < 3:
        return None

    date_str, venue, game_number_str = parts[0], parts[1], parts[2]

    try:
        parsed_date = datetime.strptime(date_str, "%Y%m%d").date()
    except ValueError:
        return None

    try:
        game_number = int(game_number_str)
    except ValueError:
        game_number = None

    return {
        "date": str(parsed_date),
        "venue": venue,
        "game_number": game_number,
    }


def list_available_dates(year: int, month: int) -> list[str]:
    """
    List all days that have data for a given year and month.
    Returns a list of date strings like ['2025-04-01', '2025-04-02', ...]
    """
    path = f"/v3/{year}/{month:02d}"
    ssh, sftp = get_sftp_client()
    try:
        days = sftp.listdir(path)
    finally:
        sftp.close()
        ssh.close()

    return [f"{year}-{month:02d}-{day}" for day in sorted(days)]