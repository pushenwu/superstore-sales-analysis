"""Clean the raw Superstore export and load it into a SQLite database."""
from pathlib import Path
import sqlite3

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "superstore.csv"
DB = ROOT / "data" / "superstore.db"


def load() -> pd.DataFrame:
    df = pd.read_csv(RAW, encoding="latin-1")
    df = df.loc[df["Sales"].notna()].copy()
    for col in ("Order Date", "Ship Date"):
        df[col] = pd.to_datetime(df[col], format="%m/%d/%Y")
    df.columns = [c.lower().replace(" ", "_").replace("-", "_") for c in df.columns]
    df = df.drop(columns=["country"]).drop_duplicates()
    return df


def main() -> None:
    df = load()
    DB.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB) as conn:
        df.to_sql("orders", conn, if_exists="replace", index=False)
    print(f"loaded {len(df):,} rows into {DB.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
