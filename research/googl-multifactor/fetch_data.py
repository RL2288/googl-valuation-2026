#!/usr/bin/env python3
"""Fetch Yahoo prices + FRED macros for GOOGL multifactor research."""
from __future__ import annotations

import io
import time
from pathlib import Path

import pandas as pd
import requests
import yfinance as yf

from config import (
    BENCHMARKS,
    CACHE,
    CROSS_ASSETS,
    DATA,
    FRED_SERIES,
    PEERS,
    START,
    TICKER,
)

DATA.mkdir(parents=True, exist_ok=True)
CACHE.mkdir(parents=True, exist_ok=True)

UA = {"User-Agent": "googl-multifactor-research/1.0 (educational; contact: research)"}


def _yf_history(symbol: str, start: str = START) -> pd.Series:
    t = yf.Ticker(symbol)
    h = t.history(start=start, auto_adjust=True)
    if h.empty:
        raise RuntimeError(f"No Yahoo data for {symbol}")
    s = h["Close"].copy()
    s.index = pd.to_datetime(s.index).tz_localize(None).normalize()
    s.name = symbol
    return s


def fetch_prices() -> pd.DataFrame:
    symbols = [TICKER] + PEERS + BENCHMARKS + list(CROSS_ASSETS.keys())
    frames = {}
    for sym in symbols:
        print(f"  yahoo {sym} ...", flush=True)
        try:
            frames[sym] = _yf_history(sym)
        except Exception as e:
            print(f"  WARN {sym}: {e}")
        time.sleep(0.15)
    px = pd.DataFrame(frames).sort_index()
    # Master calendar = target ticker trading days (avoid holiday rows from other feeds)
    if TICKER in px.columns:
        px = px.loc[px[TICKER].notna()].copy()
    # rename cross assets
    rename = {k: v for k, v in CROSS_ASSETS.items()}
    rename.update({"^GSPC": "spx", "^IXIC": "ndx", "QQQ": "qqq", "XLK": "xlk"})
    px = px.rename(columns=rename)
    # ffill sparse cross-asset holes within GOOGL calendar
    px = px.ffill(limit=3)
    out = DATA / "prices.csv"
    px.to_csv(out)
    print(f"wrote {out} shape={px.shape}")
    return px


def fetch_fred_series(series_id: str) -> pd.Series:
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}"
    r = requests.get(url, headers=UA, timeout=60)
    r.raise_for_status()
    df = pd.read_csv(io.StringIO(r.text))
    date_col = df.columns[0]
    val_col = df.columns[1]
    df[date_col] = pd.to_datetime(df[date_col])
    df[val_col] = pd.to_numeric(df[val_col], errors="coerce")
    s = df.set_index(date_col)[val_col].sort_index()
    s = s.loc[s.index >= START]
    s.name = series_id
    return s


def fetch_fred() -> pd.DataFrame:
    frames = {}
    for sid, name in FRED_SERIES.items():
        print(f"  fred {sid} -> {name} ...", flush=True)
        try:
            s = fetch_fred_series(sid)
            frames[name] = s
            time.sleep(0.2)
        except Exception as e:
            print(f"  WARN {sid}: {e}")
    fred = pd.DataFrame(frames).sort_index()
    out = DATA / "fred.csv"
    fred.to_csv(out)
    print(f"wrote {out} shape={fred.shape}")
    return fred


def freshness_snapshot(px: pd.DataFrame, fred: pd.DataFrame) -> pd.DataFrame:
    rows = []
    today = pd.Timestamp.today().normalize()

    def add(name, series, unit=""):
        if series is None or series.dropna().empty:
            rows.append({"series": name, "value": None, "asof": None, "lag_days": None, "stale": True})
            return
        s = series.dropna()
        asof = s.index[-1]
        val = float(s.iloc[-1])
        lag = int((today - asof).days)
        # trading-day stale heuristic: calendar > 5 days ~ >3 sessions around weekends
        rows.append(
            {
                "series": name,
                "value": val,
                "asof": asof.date().isoformat(),
                "lag_days": lag,
                "stale": lag > 5,
                "unit": unit,
            }
        )

    add("GOOGL", px.get(TICKER), "USD")
    for c in ["spx", "ndx", "vix", "gold", "tlt", "dxy", "oil", "xlk"]:
        if c in px.columns:
            add(c, px[c])
    for c in ["ust10y", "real10y", "ust2y", "fedfunds", "cpi", "breakeven10y", "nfci"]:
        if c in fred.columns:
            add(c, fred[c])

    snap = pd.DataFrame(rows)
    snap.to_csv(DATA / "freshness.csv", index=False)
    print(snap.to_string(index=False))
    return snap


def main():
    print("=== fetch_data ===")
    px = fetch_prices()
    fred = fetch_fred()
    freshness_snapshot(px, fred)
    print("done fetch_data")


if __name__ == "__main__":
    main()
