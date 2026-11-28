#!/usr/bin/env python3
"""Build point-in-time fundamentals from SEC EDGAR companyfacts (by filed date).

Uses Alphabet CIK + legacy Google Inc CIK. Prefers quarterly `frame` (CYxxxxQn),
falls back to fp=Q* non-YTD. Diluted EPS taken directly when available.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests
import yfinance as yf

from config import CACHE, CIK, DATA, START, TICKER

DATA.mkdir(parents=True, exist_ok=True)
CACHE.mkdir(parents=True, exist_ok=True)
UA = {
    "User-Agent": "GOOGL Multifactor Research contact@example.com",
    "Accept-Encoding": "gzip, deflate",
}
LEGACY_CIK = "0001288776"  # Google Inc
SPLIT_DATE = pd.Timestamp("2022-07-15")
SPLIT_FACTOR = 20.0


def download_companyfacts(cik: str) -> dict:
    path = CACHE / f"companyfacts_{cik}.json"
    if path.exists() and path.stat().st_size > 1000:
        age_h = (time.time() - path.stat().st_mtime) / 3600
        if age_h < 24:
            print(f"cache hit {path}")
            return json.loads(path.read_text())
    url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"
    print(f"download {url}")
    r = requests.get(url, headers=UA, timeout=120)
    r.raise_for_status()
    path.write_text(r.text)
    time.sleep(0.4)
    return r.json()


def _unit_entries(facts: dict, taxonomy: str, tag: str, unit_pref=("USD", "shares", "USD/shares")) -> list[dict]:
    try:
        units = facts["facts"][taxonomy][tag]["units"]
    except KeyError:
        return []
    for u in unit_pref:
        if u in units:
            return units[u]
    # any
    if units:
        return units[list(units.keys())[0]]
    return []


def extract_quarterly(facts: dict, taxonomy: str, tag: str, unit_pref=("USD",)) -> pd.DataFrame:
    entries = _unit_entries(facts, taxonomy, tag, unit_pref)
    rows = []
    for e in entries:
        if "filed" not in e or "val" not in e or "end" not in e:
            continue
        form = str(e.get("form", ""))
        if form and not any(x in form for x in ("10-Q", "10-K", "10-Q/A", "10-K/A")):
            continue
        frame = str(e.get("frame") or "")
        fp = str(e.get("fp") or "")
        # Prefer pure quarterly frames: CY2024Q1 (not YTD)
        is_q_frame = bool(frame) and ("Q" in frame) and ("YTD" not in frame) and frame.startswith("CY")
        is_ytd_frame = "YTD" in frame
        is_q_fp = fp in {"Q1", "Q2", "Q3"}
        is_annual = fp == "FY" or (frame.startswith("CY") and "Q" not in frame and not is_ytd_frame)
        if is_ytd_frame:
            continue
        if not (is_q_frame or is_q_fp or is_annual):
            continue
        rows.append(
            {
                "filed": e["filed"],
                "end": e["end"],
                "fy": e.get("fy"),
                "fp": fp,
                "form": form,
                "frame": frame,
                "val": float(e["val"]),
                "is_q_frame": is_q_frame,
                "is_annual": bool(is_annual and not is_q_frame and not is_q_fp),
            }
        )
    if not rows:
        return pd.DataFrame()
    df = pd.DataFrame(rows)
    df["filed"] = pd.to_datetime(df["filed"])
    df["end"] = pd.to_datetime(df["end"])
    # Prefer explicit quarterly frames over bare fp (often YTD when frame is null)
    df = df.sort_values(["end", "is_q_frame", "filed"], ascending=[True, False, True])
    qdf = df[df["is_q_frame"] | (~df["is_annual"])].copy()
    if qdf.empty:
        qdf = df.copy()
    first = qdf.groupby("end", as_index=False).first().sort_values("end")
    return first


def decumulate_ytd(df: pd.DataFrame, col: str) -> pd.Series:
    """Convert YTD-in-disguise quarterly values to single-quarter flow."""
    s = df[col].astype(float).copy()
    if s.dropna().empty:
        return s
    out = s.copy()
    years = pd.Series(s.index.year, index=s.index)
    for year, idx in years.groupby(years).groups.items():
        ix = list(idx)
        vals = s.loc[ix]
        # If Q2/Q3 look like cumulative vs prior in same year, difference them
        running = None
        for i, dt in enumerate(ix):
            v = vals.loc[dt]
            if pd.isna(v):
                continue
            if i == 0 or running is None:
                out.loc[dt] = v
                running = v
                continue
            # cumulative if larger than prior running by >20% and larger than prior quarter level
            if v > running * 1.15:
                out.loc[dt] = v - running
                running = v
            else:
                out.loc[dt] = v
                running = running + v  # treat as quarterly already
    return out


def merge_ciks(tag_specs: dict) -> dict[str, pd.DataFrame]:
    facts_list = [download_companyfacts(CIK), download_companyfacts(LEGACY_CIK)]
    out = {}
    for name, (tax, tag, units) in tag_specs.items():
        parts = []
        for facts in facts_list:
            part = extract_quarterly(facts, tax, tag, units)
            if not part.empty:
                parts.append(part)
        if not parts:
            print(f"  missing {name}/{tag}")
            continue
        df = pd.concat(parts, ignore_index=True)
        df = df.sort_values(["end", "filed"]).groupby("end", as_index=False).first()
        if name == "capex":
            df["val"] = df["val"].abs()
        out[name] = df.set_index("end")[["val", "filed"]].rename(columns={"val": name, "filed": f"{name}_filed"})
        print(f"  {name}: {len(out[name])} periods")
    return out


def yahoo_shares_daily(price_index: pd.DatetimeIndex) -> pd.Series:
    t = yf.Ticker(TICKER)
    s = t.get_shares_full(start="2005-01-01")
    if s is None or len(s) == 0:
        return pd.Series(index=price_index, dtype=float)
    s.index = pd.to_datetime(s.index).tz_localize(None).normalize()
    s = s[~s.index.duplicated(keep="last")].sort_index().astype(float)
    # Pre-split Yahoo share counts are class-level; scale to post-split equivalent for adj prices
    s.loc[s.index < SPLIT_DATE] = s.loc[s.index < SPLIT_DATE] * SPLIT_FACTOR
    idx = price_index.union(s.index)
    idx = idx[~idx.duplicated()].sort_values()
    daily = s.reindex(idx).ffill().reindex(price_index)
    return daily


def build_fundamentals() -> pd.DataFrame:
    tags = {
        "revenue": ("us-gaap", "RevenueFromContractWithCustomerExcludingAssessedTax", ("USD",)),
        "revenue_alt": ("us-gaap", "Revenues", ("USD",)),
        "opinc": ("us-gaap", "OperatingIncomeLoss", ("USD",)),
        "netinc": ("us-gaap", "NetIncomeLoss", ("USD",)),
        "ocf": ("us-gaap", "NetCashProvidedByUsedInOperatingActivities", ("USD",)),
        "capex": ("us-gaap", "PaymentsToAcquirePropertyPlantAndEquipment", ("USD",)),
        "shares": ("us-gaap", "WeightedAverageNumberOfDilutedSharesOutstanding", ("shares",)),
        "eps_diluted": ("us-gaap", "EarningsPerShareDiluted", ("USD/shares",)),
    }
    series = merge_ciks(tags)
    if "revenue" not in series and "revenue_alt" in series:
        series["revenue"] = series["revenue_alt"].rename(
            columns={"revenue_alt": "revenue", "revenue_alt_filed": "revenue_filed"}
        )

    keys = [k for k in ["revenue", "opinc", "netinc", "ocf", "capex", "shares", "eps_diluted"] if k in series]
    fund = None
    for k in keys:
        fund = series[k] if fund is None else fund.join(series[k], how="outer")
    fund = fund.sort_index()

    for col in ["revenue", "opinc", "netinc", "ocf", "capex"]:
        if col in fund.columns:
            fund[col] = decumulate_ytd(fund, col)

    for col in ["revenue", "opinc", "netinc", "ocf", "capex"]:
        if col in fund.columns:
            fund[f"{col}_ttm"] = fund[col].rolling(4, min_periods=4).sum()

    fund["fcf_ttm"] = fund.get("ocf_ttm") - fund.get("capex_ttm")
    fund["op_margin"] = fund["opinc"] / fund["revenue"]
    fund["op_margin_ttm"] = fund["opinc_ttm"] / fund["revenue_ttm"]

    # Split-adjust diluted shares & EPS for price series that is split-adjusted
    if "shares" in fund.columns:
        pre = fund.index < SPLIT_DATE
        fund.loc[pre, "shares"] = fund.loc[pre, "shares"] * SPLIT_FACTOR
    if "eps_diluted" in fund.columns:
        pre = fund.index < SPLIT_DATE
        fund.loc[pre, "eps_diluted"] = fund.loc[pre, "eps_diluted"] / SPLIT_FACTOR

    filed_cols = [c for c in fund.columns if c.endswith("_filed")]
    fund["available"] = fund[filed_cols].max(axis=1)

    out = DATA / "fundamentals_quarterly.csv"
    fund.to_csv(out)
    print(f"wrote {out} rows={len(fund)}")
    return fund


def expand_to_daily(fund: pd.DataFrame, price_index: pd.DatetimeIndex) -> pd.DataFrame:
    f = fund.dropna(subset=["available"]).copy().sort_values("available")
    f2 = f.reset_index().rename(columns={"index": "period_end", "end": "period_end"})
    if "period_end" not in f2.columns:
        f2 = f.reset_index().rename(columns={f.index.name or "end": "period_end"})
    left = pd.DataFrame({"date": price_index}).sort_values("date")
    merged = pd.merge_asof(left, f2.sort_values("available"), left_on="date", right_on="available", direction="backward")
    merged = merged.set_index("date")

    # overlay Yahoo shares where SEC missing
    yshares = yahoo_shares_daily(price_index)
    if "shares" not in merged.columns:
        merged["shares"] = np.nan
    merged["shares"] = merged["shares"].fillna(yshares)

    keep = [
        c
        for c in merged.columns
        if c
        in {
            "period_end",
            "available",
            "revenue",
            "revenue_ttm",
            "opinc",
            "opinc_ttm",
            "netinc",
            "netinc_ttm",
            "ocf_ttm",
            "capex_ttm",
            "fcf_ttm",
            "shares",
            "eps_diluted",
            "op_margin",
            "op_margin_ttm",
        }
    ]
    out = merged[keep]
    # TTM diluted EPS from quarterly if needed
    if "eps_diluted" in out.columns:
        # rebuild TTM EPS via as-of quarterly sum — approximate using last 4 reported quarterly EPS from fund
        q = fund["eps_diluted"].dropna().sort_index()
        eps_ttm = q.rolling(4, min_periods=4).sum()
        eps_df = eps_ttm.rename("eps_ttm").to_frame()
        eps_df["available"] = fund.loc[eps_df.index, "available"] if "available" in fund.columns else eps_df.index
        # map by available
        eps_pit = fund[["eps_diluted", "available"]].dropna(subset=["available"]).copy()
        # compute TTM on period index then PIT
        fund2 = fund.copy()
        fund2["eps_ttm"] = fund2["eps_diluted"].rolling(4, min_periods=4).sum()
        e2 = fund2.dropna(subset=["eps_ttm", "available"]).sort_values("available")
        e2 = e2.reset_index().rename(columns={"end": "period_end"})
        left2 = pd.DataFrame({"date": price_index}).sort_values("date")
        em = pd.merge_asof(left2, e2[["available", "eps_ttm"]], left_on="date", right_on="available", direction="backward")
        out["eps_ttm"] = em["eps_ttm"].values

    out.to_csv(DATA / "fundamentals_daily.csv")
    print(f"wrote fundamentals_daily.csv shape={out.shape} shares_nn={out['shares'].notna().sum()}")
    return out


def main():
    print("=== build_fund ===")
    fund = build_fundamentals()
    px = pd.read_csv(DATA / "prices.csv", index_col=0, parse_dates=True)
    expand_to_daily(fund, px.index)
    print("done build_fund")


if __name__ == "__main__":
    main()
