#!/usr/bin/env python3
"""Composite score quintiles + walk-forward ridge benchmark."""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge

from config import CATEGORIES, DATA, HORIZONS, MIN_Z, TICKER


def quintile_stats(score: pd.Series, fwd: pd.Series, q: int = 5) -> pd.DataFrame:
    df = pd.concat([score, fwd], axis=1).dropna()
    df.columns = ["score", "fwd"]
    try:
        df["q"] = pd.qcut(df["score"], q, labels=False, duplicates="drop")
    except ValueError:
        return pd.DataFrame()
    rows = []
    for i, g in df.groupby("q"):
        rows.append(
            {
                "quintile": int(i) + 1,
                "n": len(g),
                "mean_fwd": g["fwd"].mean(),
                "median_fwd": g["fwd"].median(),
                "hit_rate": (g["fwd"] > 0).mean(),
                "avg_score": g["score"].mean(),
            }
        )
    return pd.DataFrame(rows)


def walk_forward_ridge(z: pd.DataFrame, price: pd.Series, horizon: int = 252, train_min: int = 1000):
    cols = [c for c in z.columns if not c.startswith("Unnamed")]
    X = z[cols]
    y = price.shift(-horizon) / price - 1.0
    preds = pd.Series(index=price.index, dtype=float)
    # yearly refit
    years = sorted(set(price.index.year))
    for yr in years:
        train_end = pd.Timestamp(f"{yr}-01-01")
        test_mask = (price.index.year == yr)
        train_mask = price.index < train_end
        Xtr = X.loc[train_mask].dropna()
        ytr = y.reindex(Xtr.index).dropna()
        common = Xtr.index.intersection(ytr.index)
        if len(common) < train_min:
            continue
        model = Ridge(alpha=10.0)
        model.fit(Xtr.loc[common].fillna(0), ytr.loc[common])
        Xte = X.loc[test_mask].fillna(0)
        if Xte.empty:
            continue
        preds.loc[Xte.index] = model.predict(Xte)
    return preds


def main():
    print("=== analysis2 (quintiles / ridge) ===")
    panel = pd.read_csv(DATA / "panel.csv", index_col=0, parse_dates=True)
    z = pd.read_csv(DATA / "factors_z.csv", index_col=0, parse_dates=True)
    px = pd.read_csv(DATA / "prices.csv", index_col=0, parse_dates=True)
    price = px[TICKER]
    score = panel["composite"]

    all_q = []
    for label, h in HORIZONS.items():
        fwd = price.shift(-h) / price - 1.0
        qdf = quintile_stats(score, fwd)
        if qdf.empty:
            continue
        qdf["horizon"] = label
        all_q.append(qdf)
        print(f"\nQuintiles {label}:")
        print(qdf.to_string(index=False))
    if all_q:
        pd.concat(all_q).to_csv(DATA / "quintiles.csv", index=False)

    # category contribution latest
    latest = panel.dropna(subset=["composite"]).iloc[-1]
    cat_rows = []
    for c in CATEGORIES:
        cat_rows.append({"category": c, "z": float(latest[c]), "contrib": float(latest[c]) / 5.0})
    cat_rows.append(
        {
            "category": "composite",
            "z": float(latest["composite"]),
            "pct": float(latest["composite_pct"]),
        }
    )
    pd.DataFrame(cat_rows).to_csv(DATA / "score_latest.csv", index=False)

    # ridge benchmark (12M)
    preds = walk_forward_ridge(z, price, horizon=252)
    ridge_eval = pd.concat([preds.rename("ridge"), (price.shift(-252) / price - 1).rename("fwd")], axis=1).dropna()
    if len(ridge_eval) > 50:
        ic = ridge_eval["ridge"].corr(ridge_eval["fwd"])
        # compare to composite
        comp = score.reindex(ridge_eval.index)
        ic_c = comp.corr(ridge_eval["fwd"])
        pd.DataFrame(
            [{"ridge_IC_12M": ic, "composite_IC_12M": ic_c, "n": len(ridge_eval)}]
        ).to_csv(DATA / "ridge_benchmark.csv", index=False)
        print(f"ridge IC_12M={ic:.4f} composite IC_12M={ic_c:.4f}")
    print("done analysis2")


if __name__ == "__main__":
    main()
