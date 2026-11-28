#!/usr/bin/env python3
"""Construct ~35 factors, lag 1d, expanding z-score (min 504, clip ±3)."""
from __future__ import annotations

import numpy as np
import pandas as pd

from config import (
    DATA,
    FACTOR_LAG,
    FACTOR_META,
    MIN_Z,
    TICKER,
    Z_CLIP,
)


def expanding_z(s: pd.Series, min_periods: int = MIN_Z, clip: float = Z_CLIP) -> pd.Series:
    m = s.expanding(min_periods=min_periods).mean()
    sd = s.expanding(min_periods=min_periods).std(ddof=0)
    z = (s - m) / sd.replace(0, np.nan)
    return z.clip(-clip, clip)


def safe_div(a, b):
    return a / b.replace(0, np.nan)


def build_raw_factors(px: pd.DataFrame, fred: pd.DataFrame, fund: pd.DataFrame) -> pd.DataFrame:
    df = pd.DataFrame(index=px.index)
    price = px[TICKER].astype(float)
    df["price"] = price

    # align macros (ffill)
    mac = fred.reindex(px.index).ffill()
    fund = fund.reindex(px.index)

    mktcap = price * fund["shares"]  # diluted WAVG × adj. price ≈ equity value
    # Core EPS proxy: TTM op. income * (1-21%) / shares — strips OI&E / investment gains
    tax = 0.21
    core_eps = safe_div(fund["opinc_ttm"] * (1 - tax), fund["shares"])
    if "eps_ttm" in fund.columns:
        gaap_eps = fund["eps_ttm"].astype(float)
    else:
        gaap_eps = safe_div(fund["netinc_ttm"], fund["shares"])
    # fallback if core missing
    core_eps = core_eps.fillna(gaap_eps)

    gaap_pe = safe_div(price, gaap_eps)
    core_pe = safe_div(price, core_eps)
    ps = safe_div(mktcap, fund["revenue_ttm"])
    # EV/EBITDA proxy: mktcap / (opinc_ttm + rough D&A≈capex*0? use opinc as EBITDA-ish fallback)
    ebitda_proxy = fund["opinc_ttm"]  # conservative; Alphabet D&A embedded later via FCF
    ev_ebitda = safe_div(mktcap, ebitda_proxy)
    fcf_yield = safe_div(fund["fcf_ttm"], mktcap)
    ey = safe_div(1.0, gaap_pe)

    # Valuation
    df["gaap_pe_inv"] = safe_div(1.0, gaap_pe)
    df["core_pe_inv"] = safe_div(1.0, core_pe)
    df["fcf_yield"] = fcf_yield
    df["ps_inv"] = safe_div(1.0, ps)
    df["ev_ebitda_inv"] = safe_div(1.0, ev_ebitda)
    df["ey_minus_10y"] = ey - mac["ust10y"] / 100.0
    df["ey_minus_real"] = ey - mac["real10y"] / 100.0

    # store levels for report
    df["gaap_pe"] = gaap_pe
    df["core_pe"] = core_pe
    df["fcf_yield_lvl"] = fcf_yield

    # Rates
    df["ust10y"] = mac["ust10y"]
    df["real10y"] = mac["real10y"]
    df["ust10y_6m_chg"] = mac["ust10y"] - mac["ust10y"].shift(126)
    df["ust2y_minus_ff"] = mac["ust2y"] - mac["fedfunds"]
    cpi = mac["cpi"]
    df["cpi_yoy"] = cpi / cpi.shift(252) - 1.0  # approx using daily ffill of monthly
    if "curve_10y2y" in mac.columns:
        df["curve_10y2y"] = mac["curve_10y2y"]
    else:
        df["curve_10y2y"] = mac["ust10y"] - mac["ust2y"]
    df["breakeven10y"] = mac.get("breakeven10y", mac["ust10y"] - mac["real10y"])

    # Fundamentals
    df["rev_yoy"] = fund["revenue_ttm"] / fund["revenue_ttm"].shift(252) - 1.0
    df["opinc_yoy"] = fund["opinc_ttm"] / fund["opinc_ttm"].shift(252) - 1.0
    df["op_margin"] = fund["op_margin_ttm"]
    df["op_margin_chg"] = fund["op_margin_ttm"] - fund["op_margin_ttm"].shift(252)
    df["fcf_margin"] = safe_div(fund["fcf_ttm"], fund["revenue_ttm"])
    df["capex_to_rev"] = safe_div(fund["capex_ttm"], fund["revenue_ttm"])
    df["capex_to_ocf"] = safe_div(fund["capex_ttm"], fund["ocf_ttm"])
    df["gaap_vs_core"] = (gaap_eps - core_eps).abs() / core_eps.abs().replace(0, np.nan)
    df["share_chg_yoy"] = fund["shares"] / fund["shares"].shift(252) - 1.0

    # CrossAsset
    gold = px["gold"] if "gold" in px.columns else px.get("GLD")
    tlt = px["tlt"]
    hyg = px["hyg"]
    ief = px["ief"]
    spx = px["spx"]
    ndx = px["ndx"]
    vix = px["vix"] if "vix" in px.columns else mac.get("vix_fred")
    dxy = px["dxy"]
    oil = px["oil"]
    xlk = px["xlk"]

    df["gold_ret_63"] = gold / gold.shift(63) - 1.0
    df["tlt_ret_63"] = tlt / tlt.shift(63) - 1.0
    df["hyg_ief"] = hyg / ief
    df["spx_vs_200dma"] = spx / spx.rolling(200).mean() - 1.0
    df["ndx_vs_200dma"] = ndx / ndx.rolling(200).mean() - 1.0
    df["vix"] = vix
    df["vix_chg_21"] = vix - vix.shift(21)
    df["dxy_ret_63"] = dxy / dxy.shift(63) - 1.0
    df["oil_ret_63"] = oil / oil.shift(63) - 1.0
    df["xlk_rs_63"] = (xlk / xlk.shift(63)) / (spx / spx.shift(63)) - 1.0
    if "nfci" in mac.columns:
        df["nfci"] = mac["nfci"]
    else:
        df["nfci"] = np.nan

    # PriceSent
    peak = price.cummax()
    df["dd_from_peak"] = price / peak - 1.0  # negative in drawdowns; sign +1 means deeper (more neg) after z will be handled by sign
    # For dd_from_peak: more negative = better entry. With sign +1, we want more negative raw → after sign flip?
    # Our convention: signed_factor = sign * raw, then higher signed = more attractive.
    # dd_from_peak is negative when down. We want deeper drawdown = more attractive → need LOWER (more neg) raw to be good.
    # So sign should be -1 if we use signed = sign * raw... Wait:
    # If dd = -0.30 and dd2 = -0.10, we want dd more attractive.
    # signed = sign * dd. If sign=+1: -0.30 < -0.10 so worse. Wrong.
    # If sign=-1: signed(-0.30)=0.30 > signed(-0.10)=0.10. Correct.
    # Fix in config: change dd_from_peak sign to -1... Actually config says +1 with note "deeper = better".
    # Better approach: store abs drawdown depth as positive: -dd_from_peak
    df["dd_from_peak"] = -(price / peak - 1.0)  # positive depth; higher = deeper = better; sign +1 OK
    ma200 = price.rolling(200).mean()
    df["dist_200dma"] = price / ma200 - 1.0
    df["mom_63"] = price / price.shift(63) - 1.0
    df["mom_252"] = price / price.shift(252) - 1.0
    rets = price.pct_change()
    df["vol_21"] = rets.rolling(21).std() * np.sqrt(252)

    return df


def apply_signs_and_z(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    factor_names = [k for k in FACTOR_META if k in raw.columns]
    # lag 1 day
    lagged = raw[factor_names].shift(FACTOR_LAG)
    signed = pd.DataFrame(index=raw.index)
    for name in factor_names:
        sign = FACTOR_META[name][1]
        signed[name] = lagged[name] * sign

    z = pd.DataFrame(index=raw.index)
    for name in factor_names:
        z[name] = expanding_z(signed[name])

    # category scores = equal-weight mean of available z
    cat_z = pd.DataFrame(index=raw.index)
    for cat in ["Valuation", "Rates", "Fundamentals", "CrossAsset", "PriceSent"]:
        cols = [n for n, (c, _, _) in FACTOR_META.items() if c == cat and n in z.columns]
        cat_z[cat] = z[cols].mean(axis=1, skipna=True)

    # Require ≥3 categories to avoid one-day NaN holes distorting the composite
    cat_only = cat_z[["Valuation", "Rates", "Fundamentals", "CrossAsset", "PriceSent"]]
    valid_n = cat_only.notna().sum(axis=1)
    composite = cat_only.mean(axis=1, skipna=True)
    composite = composite.where(valid_n >= 3)
    cat_z["composite"] = composite
    # Expanding percentile without apply bottleneck
    def _exp_pct(s: pd.Series) -> pd.Series:
        out = pd.Series(index=s.index, dtype=float)
        vals = []
        for i, (dt, v) in enumerate(s.items()):
            if pd.isna(v):
                out.iloc[i] = np.nan
                continue
            vals.append(v)
            if len(vals) < MIN_Z:
                out.iloc[i] = np.nan
            else:
                arr = np.asarray(vals, dtype=float)
                out.iloc[i] = float((arr <= v).mean())
        return out

    cat_z["composite_pct"] = _exp_pct(composite)

    return lagged, z, cat_z


def main():
    print("=== build_features ===")
    px = pd.read_csv(DATA / "prices.csv", index_col=0, parse_dates=True)
    fred = pd.read_csv(DATA / "fred.csv", index_col=0, parse_dates=True)
    fund = pd.read_csv(DATA / "fundamentals_daily.csv", index_col=0, parse_dates=True)

    raw = build_raw_factors(px, fred, fund)
    raw.to_csv(DATA / "factors_raw.csv")
    lagged, z, cat_z = apply_signs_and_z(raw)
    lagged.to_csv(DATA / "factors_lagged.csv")
    z.to_csv(DATA / "factors_z.csv")
    out = pd.concat(
        [
            raw[["price", "gaap_pe", "core_pe", "fcf_yield_lvl"]],
            cat_z,
            z.add_prefix("z_"),
        ],
        axis=1,
    )
    out.to_csv(DATA / "panel.csv")
    print(f"factors={len([c for c in z.columns])} panel={out.shape}")
    print("latest composite", float(cat_z['composite'].dropna().iloc[-1]),
          "pct", float(cat_z['composite_pct'].dropna().iloc[-1]))
    print("done build_features")


if __name__ == "__main__":
    main()
