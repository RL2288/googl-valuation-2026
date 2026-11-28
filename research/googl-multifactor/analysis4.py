#!/usr/bin/env python3
"""DCA backtests + Core EPS growth × exit P/E 5Y annualized return matrix."""
from __future__ import annotations

import numpy as np
import pandas as pd

from config import DATA, TICKER


def dca_plain(price: pd.Series, start: str, end: str | None = None, freq: str = "ME", amount: float = 1000.0):
    px = price.loc[start:end].resample(freq).last().dropna()
    shares = (amount / px).sum()
    invested = amount * len(px)
    final = shares * float(price.loc[:end].iloc[-1] if end else price.iloc[-1])
    # use last overlapping
    last = float(price.reindex(px.index.union(price.index)).ffill().iloc[-1])
    final = shares * float(price.iloc[-1])
    return {"strategy": "plain_dca", "invested": invested, "final": final, "mult": final / invested, "n": len(px)}


def dca_score_tiered(price: pd.Series, score_pct: pd.Series, start: str, amount: float = 1000.0):
    """Spend more when composite pct high (more attractive)."""
    px = price.loc[start:].resample("ME").last()
    sc = score_pct.reindex(px.index).ffill()
    df = pd.concat([px.rename("px"), sc.rename("pct")], axis=1).dropna()
    # tiers: <30th → 0.5x; 30-70 → 1x; >70 → 1.5x
    w = np.where(df["pct"] >= 0.70, 1.5, np.where(df["pct"] <= 0.30, 0.5, 1.0))
    spend = amount * w
    shares = (spend / df["px"]).sum()
    invested = spend.sum()
    final = shares * float(price.iloc[-1])
    return {"strategy": "score_tiered", "invested": invested, "final": final, "mult": final / invested, "n": len(df)}


def dca_dd_tiered(price: pd.Series, start: str, amount: float = 1000.0):
    px = price.loc[start:].resample("ME").last()
    peak = price.cummax().reindex(px.index).ffill()
    dd = px / peak - 1.0
    w = np.where(dd <= -0.35, 2.0, np.where(dd <= -0.20, 1.5, np.where(dd <= -0.10, 1.25, 1.0)))
    spend = amount * w
    shares = (spend / px).sum()
    invested = float(spend.sum())
    final = shares * float(price.iloc[-1])
    return {"strategy": "dd_tiered", "invested": invested, "final": final, "mult": final / invested, "n": len(px)}


def dca_hybrid(price: pd.Series, score_pct: pd.Series, start: str, amount: float = 1000.0):
    px = price.loc[start:].resample("ME").last()
    sc = score_pct.reindex(px.index).ffill()
    peak = price.cummax().reindex(px.index).ffill()
    dd = px / peak - 1.0
    df = pd.concat([px.rename("px"), sc.rename("pct"), dd.rename("dd")], axis=1).dropna()
    w_s = np.where(df["pct"] >= 0.70, 1.5, np.where(df["pct"] <= 0.30, 0.5, 1.0))
    w_d = np.where(df["dd"] <= -0.35, 2.0, np.where(df["dd"] <= -0.20, 1.5, np.where(df["dd"] <= -0.10, 1.25, 1.0)))
    w = (w_s + w_d) / 2.0
    spend = amount * w
    shares = (spend / df["px"]).sum()
    invested = float(spend.sum())
    final = shares * float(price.iloc[-1])
    return {"strategy": "hybrid", "invested": invested, "final": final, "mult": final / invested, "n": len(df)}


def return_matrix(price: float, core_eps: float, growths: list[float], exit_pes: list[float], years: int = 5):
    """Implied 5Y annualized return = (exit_PE * EPS_T / price)^(1/T) - 1."""
    rows = []
    for g in growths:
        eps_t = core_eps * ((1 + g) ** years)
        for pe in exit_pes:
            exit_px = pe * eps_t
            ann = (exit_px / price) ** (1 / years) - 1
            rows.append({"growth": g, "exit_pe": pe, "exit_price": exit_px, "ann_return": ann})
    return pd.DataFrame(rows)


def price_map(price: float, core_eps: float, hist_pe: pd.Series, peak: float) -> dict:
    pe = hist_pe.dropna()
    out = {
        "spot": price,
        "peak": float(peak),
        "dd_now": price / float(peak) - 1,
        "core_eps": core_eps,
        "core_pe_now": price / core_eps if core_eps else np.nan,
        "pe_p10": float(pe.quantile(0.10)),
        "pe_p25": float(pe.quantile(0.25)),
        "pe_p50": float(pe.quantile(0.50)),
        "pe_bottom_implied_px": float(pe.quantile(0.10) * core_eps) if core_eps else np.nan,
        "pe_p25_implied_px": float(pe.quantile(0.25) * core_eps) if core_eps else np.nan,
    }
    for lvl in [0.15, 0.25, 0.30, 0.35, 0.40, 0.50]:
        out[f"dd_{int(lvl*100)}_px"] = float(peak) * (1 - lvl)
    return out


def main():
    print("=== analysis4 (DCA / matrix / price map) ===")
    px = pd.read_csv(DATA / "prices.csv", index_col=0, parse_dates=True)
    panel = pd.read_csv(DATA / "panel.csv", index_col=0, parse_dates=True)
    price = px[TICKER]

    start = "2015-01-01"
    rows = [
        dca_plain(price, start),
        dca_score_tiered(price, panel["composite_pct"], start),
        dca_dd_tiered(price, start),
        dca_hybrid(price, panel["composite_pct"], start),
    ]
    dca = pd.DataFrame(rows)
    dca["cagr_approx"] = dca["mult"] ** (1 / ((pd.Timestamp.today() - pd.Timestamp(start)).days / 365.25)) - 1
    dca.to_csv(DATA / "dca_results.csv", index=False)
    print(dca.to_string(index=False))

    # Core EPS latest
    core_pe = float(panel["core_pe"].dropna().iloc[-1])
    spot = float(price.iloc[-1])
    core_eps = spot / core_pe if core_pe else np.nan
    # If unrealistically tiny/huge, fallback to Yahoo-ish core: use op-income based already in panel

    growths = [0.05, 0.08, 0.10, 0.12, 0.15, 0.18]
    exit_pes = [12, 15, 18, 20, 22, 25, 28]
    mat = return_matrix(spot, core_eps, growths, exit_pes, years=5)
    mat.to_csv(DATA / "return_matrix_5y.csv", index=False)
    # pivot for report
    piv = mat.pivot(index="growth", columns="exit_pe", values="ann_return")
    piv.to_csv(DATA / "return_matrix_5y_pivot.csv")
    print("\n5Y ann return matrix:")
    print((piv * 100).round(1).to_string())

    pmap = price_map(spot, core_eps, panel["core_pe"], float(price.cummax().iloc[-1]))
    pd.DataFrame([pmap]).to_csv(DATA / "price_map.csv", index=False)
    print("\nprice map:", pmap)
    print("done analysis4")


if __name__ == "__main__":
    main()
