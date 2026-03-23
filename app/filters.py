import pandas as pd
from typing import Optional


def filter_pitches(
    df: pd.DataFrame,
    pitcher: Optional[str] = None,
    batter: Optional[str] = None,
    pitch_type: Optional[str] = None,
    date: Optional[str] = None,
    inning: Optional[int] = None,
    min_velocity: Optional[float] = None,
    max_velocity: Optional[float] = None,
) -> pd.DataFrame:
    """
    Filter a Trackman DataFrame by common pitch/hit tracking fields.

    Column names here follow standard Trackman CSV export naming conventions.
    Adjust column names below if your export uses different headers.
    """

    # --- Pitcher name filter ---
    if pitcher:
        col = _find_col(df, ["Pitcher", "pitcher", "PitcherName"])
        if col:
            df = df[df[col].str.lower().str.contains(pitcher.lower(), na=False)]

    # --- Batter name filter ---
    if batter:
        col = _find_col(df, ["Batter", "batter", "BatterName"])
        if col:
            df = df[df[col].str.lower().str.contains(batter.lower(), na=False)]

    # --- Pitch type filter (e.g. "Fastball", "Curveball") ---
    if pitch_type:
        col = _find_col(df, ["TaggedPitchType", "AutoPitchType", "PitchType"])
        if col:
            df = df[df[col].str.lower() == pitch_type.lower()]

    # --- Date filter (expects "YYYY-MM-DD") ---
    if date:
        col = _find_col(df, ["Date", "GameDate", "date"])
        if col:
            df[col] = pd.to_datetime(df[col], errors="coerce")
            df = df[df[col].dt.strftime("%Y-%m-%d") == date]

    # --- Inning filter ---
    if inning is not None:
        col = _find_col(df, ["Inning", "inning"])
        if col:
            df = df[df[col] == inning]

    # --- Velocity range filter ---
    vel_col = _find_col(df, ["RelSpeed", "Velocity", "PitchSpeed"])
    if vel_col:
        if min_velocity is not None:
            df = df[df[vel_col] >= min_velocity]
        if max_velocity is not None:
            df = df[df[vel_col] <= max_velocity]

    return df.reset_index(drop=True)


def _find_col(df: pd.DataFrame, candidates: list[str]) -> Optional[str]:
    """Return the first matching column name found in the DataFrame."""
    for name in candidates:
        if name in df.columns:
            return name
    return None
