#!/usr/bin/env python3
"""Single-factor IC: 3/6/12/36M, half-sample stability, overlap-adjusted t."""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from config import DATA, FACTOR_META, HORIZONS, TICKER


def overlap_t(ic_series: pd.Series, horizon: int) -> float:
    """Newey-West style t using effective sample ≈ n/horizon."""
    x = ic_series.dropna()
    if len(x) < 10:
        return np.nan
    n = len(x)
    mean = x.mean()
    # simple overlap adjustment: se = std / sqrt(n/h)
    se = x.std(ddof=1) / np.sqrt(max(n / max(horizon, 1), 1))
    if se == 0 or np.isnan(se):
        return np.nan
    return mean / se


def rolling_ic(factor: pd.Series, fwd: pd.Series, min_obs: int = 60) -> float:
    df = pd.concat([factor, fwd], axis=1).dropna()
    if len(df) < min_obs:
        return np.nan
    return float(df.iloc[:, 0].corr(df.iloc[:, 1]))


def main():
    print("=== analysis (IC) ===")
    px = pd.read_csv(DATA / "prices.csv", index_col=0, parse_dates=True)
    z = pd.read_csv(DATA / "factors_z.csv", index_col=0, parse_dates=True)
    price = px[TICKER]

    rows = []
    for name in [c for c in FACTOR_META if c in z.columns]:
        cat, sign, desc = FACTOR_META[name]
        f = z[name]
        row = {"factor": name, "category": cat, "sign": sign, "desc": desc}
        for label, h in HORIZONS.items():
            fwd = price.shift(-h) / price - 1.0
            aligned = pd.concat([f, fwd], axis=1).dropna()
            aligned.columns = ["f", "r"]
            ic = aligned["f"].corr(aligned["r"]) if len(aligned) > 50 else np.nan
            # daily IC series via expanding window ends — use non-overlapping period ends for t
            # Spearmans on monthly samples
            monthly = aligned.resample("ME").last().dropna()
            if len(monthly) > 12:
                ics = []
                # rolling 36m IC for stability
                for i in range(36, len(monthly)):
                    w = monthly.iloc[i - 36 : i]
                    ics.append(w["f"].corr(w["r"]))
                ic_ts = pd.Series(ics)
                tstat = overlap_t(ic_ts, max(h // 21, 1))
            else:
                tstat = np.nan
            # half stability
            mid = len(aligned) // 2
            ic1 = aligned.iloc[:mid]["f"].corr(aligned.iloc[:mid]["r"]) if mid > 50 else np.nan
            ic2 = aligned.iloc[mid:]["f"].corr(aligned.iloc[mid:]["r"]) if mid > 50 else np.nan
            row[f"IC_{label}"] = ic
            row[f"t_{label}"] = tstat
            row[f"IC1_{label}"] = ic1
            row[f"IC2_{label}"] = ic2
            row[f"stable_{label}"] = (
                np.sign(ic1) == np.sign(ic2) if pd.notna(ic1) and pd.notna(ic2) else False
            )
        rows.append(row)

    ic_df = pd.DataFrame(rows)
    ic_df = ic_df.sort_values("IC_12M", ascending=False)
    ic_df.to_csv(DATA / "ic_table.csv", index=False)
    print(ic_df[["factor", "category", "IC_3M", "IC_6M", "IC_12M", "IC_36M", "stable_12M"]].to_string(index=False))
    print("done analysis")


if __name__ == "__main__":
    main()
