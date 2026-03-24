"""
data_loader.py — Loads raw sheets from the MS Dhoni Excel file.
"""

import pandas as pd

EXCEL_PATH = "MS_Dhoni_INT.xlsx"

SHEET_BATTING    = "Batting_INT"
SHEET_KEEPING    = "Keeping_INT"
SHEET_CAPTAINCY  = "Captaincy_INT"


def load_batting() -> pd.DataFrame:
    """Load raw batting innings data."""
    return pd.read_excel(EXCEL_PATH, sheet_name=SHEET_BATTING)


def load_keeping() -> pd.DataFrame:
    """Load raw wicketkeeping match data."""
    return pd.read_excel(EXCEL_PATH, sheet_name=SHEET_KEEPING)


def load_captaincy() -> pd.DataFrame:
    """Load format-level captaincy summary."""
    df = pd.read_excel(EXCEL_PATH, sheet_name=SHEET_CAPTAINCY)
    # Strip non-breaking spaces from column names
    df.columns = [c.strip().replace("\xa0", "") for c in df.columns]
    return df


def load_all() -> dict:
    """Return all three DataFrames in a dict."""
    return {
        "batting":   load_batting(),
        "keeping":   load_keeping(),
        "captaincy": load_captaincy(),
    }
