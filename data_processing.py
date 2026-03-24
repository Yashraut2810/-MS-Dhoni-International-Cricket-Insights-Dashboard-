"""
data_processing.py — Cleans and transforms raw DataFrames into
analysis-ready structures used throughout the Streamlit app.
"""

import pandas as pd
import numpy as np


# ---------------------------------------------------------------------------
# Batting
# ---------------------------------------------------------------------------

def clean_batting(df: pd.DataFrame) -> pd.DataFrame:
    """
    • Parse dates
    • Convert Runs to numeric (drop DNB / TDNB rows)
    • Mark not-outs
    • Normalise format labels
    """
    df = df.copy()
    df["Date"] = pd.to_datetime(df["Date"], dayfirst=True, errors="coerce")
    df["Year"] = df["Date"].dt.year

    # Flag not-outs before converting runs
    df["NotOut"] = df["Dismissal"].str.strip().eq("Not Out")

    # Drop did-not-bat rows
    df = df[~df["Runs"].astype(str).str.upper().isin(["DNB", "TDNB", "SUB"])].copy()

    # Strip trailing "*" (not-out marker in some datasets) and convert
    df["Runs"] = df["Runs"].astype(str).str.replace("*", "", regex=False)
    df["Runs"] = pd.to_numeric(df["Runs"], errors="coerce")
    df.dropna(subset=["Runs"], inplace=True)
    df["Runs"] = df["Runs"].astype(int)

    # Normalise format
    fmt_map = {"T20": "T20I", "T20I": "T20I", "ODI": "ODI", "Test": "Test"}
    df["Format"] = df["Match_Type"].map(fmt_map).fillna(df["Match_Type"])

    # Milestones
    df["Is50"]  = (df["Runs"] >= 50) & (df["Runs"] < 100)
    df["Is100"] = df["Runs"] >= 100

    return df


def batting_kpis(df: pd.DataFrame) -> dict:
    """Compute top-level batting KPIs."""
    total_runs = int(df["Runs"].sum())
    innings     = len(df)
    not_outs    = int(df["NotOut"].sum())
    dismissals  = innings - not_outs
    average     = round(total_runs / dismissals, 2) if dismissals else 0
    total_bf    = int(df["BF"].sum())
    sr          = round((total_runs / total_bf) * 100, 2) if total_bf else 0
    fifties     = int(df["Is50"].sum())
    hundreds    = int(df["Is100"].sum())
    sixes       = int(df["6s"].sum())
    fours       = int(df["4s"].sum())
    hs          = int(df["Runs"].max())
    matches     = df["Match_ID"].nunique()

    return {
        "total_runs": total_runs,
        "innings":    innings,
        "average":    average,
        "strike_rate": sr,
        "fifties":    fifties,
        "hundreds":   hundreds,
        "sixes":      sixes,
        "fours":      fours,
        "highest_score": hs,
        "matches":    matches,
    }


def runs_by_format(df: pd.DataFrame) -> pd.DataFrame:
    return df.groupby("Format")["Runs"].sum().reset_index()


def avg_sr_by_format(df: pd.DataFrame) -> pd.DataFrame:
    """Average and Strike Rate per format."""
    result = []
    for fmt, g in df.groupby("Format"):
        runs = int(g["Runs"].sum())
        dis  = len(g) - int(g["NotOut"].sum())
        avg  = round(runs / dis, 2) if dis else 0
        bf   = int(g["BF"].sum())
        sr   = round((runs / bf) * 100, 2) if bf else 0
        result.append({"Format": fmt, "Average": avg, "StrikeRate": sr})
    return pd.DataFrame(result)


def milestones_by_format(df: pd.DataFrame) -> pd.DataFrame:
    return df.groupby("Format")[["Is50", "Is100"]].sum().reset_index().rename(
        columns={"Is50": "Fifties", "Is100": "Hundreds"}
    )


def runs_by_year(df: pd.DataFrame) -> pd.DataFrame:
    return df.groupby(["Year", "Format"])["Runs"].sum().reset_index()


# ---------------------------------------------------------------------------
# Wicketkeeping
# ---------------------------------------------------------------------------

def clean_keeping(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["Start Date"] = pd.to_datetime(df["Start Date"], dayfirst=True, errors="coerce")
    df["Year"] = df["Start Date"].dt.year
    for col in ["Catches", "Stumped", "Dismissals", "Catches_as_wk", "Catches_as_fielder"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(int)
    fmt_map = {"T20": "T20I", "T20I": "T20I", "ODI": "ODI", "Test": "Test"}
    df["Format"] = df["Format"].map(fmt_map).fillna(df["Format"])
    return df


def keeping_kpis(df: pd.DataFrame) -> dict:
    return {
        "total_catches":   int(df["Catches"].sum()),
        "total_stumpings": int(df["Stumped"].sum()),
        "total_dismissals": int(df["Dismissals"].sum()),
    }


def dismissals_by_format(df: pd.DataFrame) -> pd.DataFrame:
    return df.groupby("Format")[["Catches", "Stumped"]].sum().reset_index()


# ---------------------------------------------------------------------------
# Captaincy
# ---------------------------------------------------------------------------

def clean_captaincy(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [c.strip().replace("\xa0", "") for c in df.columns]
    # Drop the "Total" row for per-format charts
    df_formats = df[df["Format"].str.strip().str.lower() != "total"].copy()
    for col in ["Matches", "Won", "Lost"]:
        df_formats[col] = pd.to_numeric(df_formats[col], errors="coerce").fillna(0).astype(int)
    df_formats["Win%"] = (df_formats["Won"] / df_formats["Matches"] * 100).round(1)
    return df_formats


def captaincy_kpis(df_raw: pd.DataFrame) -> dict:
    """Pull kpis from the Total row."""
    df_raw.columns = [c.strip().replace("\xa0", "") for c in df_raw.columns]
    total = df_raw[df_raw["Format"].str.strip().str.lower() == "total"]
    if total.empty:
        total = df_raw.iloc[[-1]]
    row = total.iloc[0]

    # Win% can be stored as 0-1 or 0-100
    wp = float(str(row.get("Win %", 0)).replace("*", "").strip() or 0)
    if wp <= 1:
        wp = round(wp * 100, 1)

    return {
        "capt_matches": int(row["Matches"]),
        "capt_wins":    int(row["Won"]),
        "capt_losses":  int(row["Lost"]),
        "win_pct":      wp,
    }


# ---------------------------------------------------------------------------
# Filter helper
# ---------------------------------------------------------------------------

def apply_filters(batting: pd.DataFrame,
                  keeping: pd.DataFrame,
                  formats: list,
                  year_range: tuple) -> tuple:
    """Apply sidebar filters to batting and keeping DataFrames."""
    b = batting.copy()
    k = keeping.copy()

    if formats:
        b = b[b["Format"].isin(formats)]
        k = k[k["Format"].isin(formats)]

    if year_range:
        lo, hi = year_range
        b = b[(b["Year"] >= lo) & (b["Year"] <= hi)]
        k = k[(k["Year"] >= lo) & (k["Year"] <= hi)]

    return b, k
