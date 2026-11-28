#!/usr/bin/env python3
"""Drawdown study, valuation×price 2×2, analog table vs historical selloffs."""
from __future__ import annotations

import numpy as np
import pandas as pd

from config import DATA, DRAWDOWN_LEVELS, TICKER


def first_touch_events(price: pd.Series, levels: list[float]) -> pd.DataFrame:
    """Find local peak-to-trough first touches of drawdown levels."""
    peak = price.cummax()
    dd = price / peak - 1.0
    rows = []
    # segment by new highs
    in_dd = False
    peak_date = price.index[0]
    peak_px = float(price.iloc[0])
    touched = set()
    for dt, px, d in zip(price.index, price.values, dd.values):
        if px >= peak_px * 0.999 and d > -0.02:
            # new regime near highs
            peak_date = dt
            peak_px = float(px)
            touched = set()
            in_dd = False
            continue
        in_dd = True
        for lvl in levels:
            key = lvl
            if key in touched:
                continue
            if d <= lvl:
                touched.add(key)
                # forward stats
                fut = price.loc[dt:]
                # 12M forward
                idx = price.index.get_loc(dt)
                fwd_12 = np.nan
                further = np.nan
                if isinstance(idx, int) and idx + 252 < len(price):
                    fwd_12 = float(price.iloc[idx + 252] / px - 1)
                # further drawdown after touch
                window = price.iloc[idx : idx + 252] if isinstance(idx, int) else price.loc[dt:]
                further = float(window.min() / px - 1)
                rows.append(
                    {
                        "level": lvl,
                        "touch_date": dt,
                        "touch_price": float(px),
                        "peak_date": peak_date,
                        "peak_price": peak_px,
                        "dd_at_touch": float(d),
                        "fwd_12m": fwd_12,
                        "further_dd_1y": further,
                    }
                )
    return pd.DataFrame(rows)


def two_by_two(panel: pd.DataFrame, price: pd.Series) -> pd.DataFrame:
    """Valuation cheap/expensive × price stress high/low."""
    df = panel[["core_pe", "composite"]].copy()
    df["dd"] = panel.get("z_dd_from_peak")
    if "z_dd_from_peak" not in panel.columns:
        # reconstruct from price
        peak = price.cummax()
        df["dd_depth"] = -(price / peak - 1.0)
    else:
        df["dd_depth"] = panel["price"]  # placeholder replaced below
        peak = price.cummax()
        df["dd_depth"] = -(price / peak - 1.0)

    df["fwd_12m"] = price.shift(-252) / price - 1.0
    df = df.dropna(subset=["core_pe", "dd_depth", "fwd_12m"])
    pe_med = df["core_pe"].median()
    dd_med = df["dd_depth"].median()
    df["val_bin"] = np.where(df["core_pe"] < pe_med, "cheap", "expensive")
    df["stress_bin"] = np.where(df["dd_depth"] > dd_med, "stress", "calm")
    out = (
        df.groupby(["val_bin", "stress_bin"])
        .agg(n=("fwd_12m", "size"), mean_fwd=("fwd_12m", "mean"), hit=("fwd_12m", lambda x: (x > 0).mean()))
        .reset_index()
    )
    return out


def analog_table(price: pd.Series, panel: pd.DataFrame, current_dd: float) -> pd.DataFrame:
    """Find historical dates with similar drawdown depth & valuation."""
    peak = price.cummax()
    dd = price / peak - 1.0
    core_pe = panel["core_pe"]
    cur_pe = float(core_pe.dropna().iloc[-1])
    # candidates: drawdown within 5pp of current, PE within 30%
    cur_depth = -current_dd if current_dd < 0 else current_dd
    depth = -dd
    mask = (depth - cur_depth).abs() < 0.05
    mask &= ((core_pe / cur_pe - 1).abs() < 0.35) | core_pe.isna()
    # exclude last 60 days
    mask &= price.index < price.index[-1] - pd.Timedelta(days=60)
    cands = price.index[mask]
    rows = []
    for dt in cands:
        idx = price.index.get_loc(dt)
        if not isinstance(idx, int):
            continue
        row = {
            "date": dt.date().isoformat(),
            "price": float(price.iloc[idx]),
            "dd": float(dd.iloc[idx]),
            "core_pe": float(core_pe.iloc[idx]) if pd.notna(core_pe.iloc[idx]) else np.nan,
        }
        for h, label in [(63, "3M"), (126, "6M"), (252, "12M"), (756, "36M")]:
            if idx + h < len(price):
                row[f"fwd_{label}"] = float(price.iloc[idx + h] / price.iloc[idx] - 1)
            else:
                row[f"fwd_{label}"] = np.nan
        rows.append(row)
    out = pd.DataFrame(rows)
    if out.empty:
        return out
    # diversify: take local minima of drawdown clusters (weekly)
    out["date"] = pd.to_datetime(out["date"])
    out = out.sort_values("dd").groupby(pd.Grouper(key="date", freq="ME")).first().dropna(how="all")
    out = out.reset_index().sort_values("date")
    return out.tail(15)


def main():
    print("=== analysis3 (drawdowns / 2x2 / analogs) ===")
    px = pd.read_csv(DATA / "prices.csv", index_col=0, parse_dates=True)
    panel = pd.read_csv(DATA / "panel.csv", index_col=0, parse_dates=True)
    price = px[TICKER]

    events = first_touch_events(price, DRAWDOWN_LEVELS)
    if not events.empty:
        summary = (
            events.groupby("level")
            .agg(
                n=("touch_date", "count"),
                avg_fwd_12m=("fwd_12m", "mean"),
                med_fwd_12m=("fwd_12m", "median"),
                avg_further=("further_dd_1y", "mean"),
                hit=("fwd_12m", lambda x: (x.dropna() > 0).mean()),
            )
            .reset_index()
        )
        events.to_csv(DATA / "drawdown_events.csv", index=False)
        summary.to_csv(DATA / "drawdown_summary.csv", index=False)
        print(summary.to_string(index=False))

    t22 = two_by_two(panel, price)
    t22.to_csv(DATA / "val_price_2x2.csv", index=False)
    print("\n2x2:")
    print(t22.to_string(index=False))

    peak = price.cummax()
    cur_dd = float(price.iloc[-1] / peak.iloc[-1] - 1)
    analogs = analog_table(price, panel, cur_dd)
    analogs.to_csv(DATA / "analogs.csv", index=False)
    print(f"\ncurrent dd={cur_dd:.1%} analogs={len(analogs)}")
    print("done analysis3")


if __name__ == "__main__":
    main()
