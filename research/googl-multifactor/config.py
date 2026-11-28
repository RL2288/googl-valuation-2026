"""GOOGL multifactor research config — ticker/CIK/peers/factor signs only."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
FIGS = ROOT / "figures"
CACHE = ROOT / "cache"

TICKER = "GOOGL"
CIK = "0001652044"
PEERS = ["MSFT", "META", "AMZN", "AAPL"]
BENCHMARKS = ["^GSPC", "^IXIC", "QQQ", "XLK"]
CROSS_ASSETS = {
    "GLD": "gold",
    "TLT": "tlt",
    "HYG": "hyg",
    "IEF": "ief",
    "^VIX": "vix",
    "DX-Y.NYB": "dxy",
    "CL=F": "oil",
}

# FRED series (public CSV, no API key required)
FRED_SERIES = {
    "DGS10": "ust10y",
    "DFII10": "real10y",
    "DGS2": "ust2y",
    "DFF": "fedfunds",
    "CPIAUCSL": "cpi",
    "T10YIE": "breakeven10y",
    "T10Y2Y": "curve_10y2y",
    "NFCI": "nfci",
    "VIXCLS": "vix_fred",
}

START = "2005-01-01"
MIN_Z = 504  # ~2y trading days
Z_CLIP = 3.0
FACTOR_LAG = 1

# Ex-ante economic signs: +1 = higher raw factor → bullish for forward returns
# (after sign flip, higher signed z = more attractive)
FACTOR_META = {
    # Valuation (+ = cheaper / higher yield is good)
    "gaap_pe_inv": ("Valuation", +1, "1/GAAP P/E"),
    "core_pe_inv": ("Valuation", +1, "1/Core P/E (op. income proxy)"),
    "fcf_yield": ("Valuation", +1, "FCF / mkt cap"),
    "ps_inv": ("Valuation", +1, "1/P/S"),
    "ev_ebitda_inv": ("Valuation", +1, "1/EV/EBITDA"),
    "ey_minus_10y": ("Valuation", +1, "E/P − 10Y"),
    "ey_minus_real": ("Valuation", +1, "E/P − real 10Y"),
    # Rates (− = higher rates compress multiples)
    "ust10y": ("Rates", -1, "10Y nominal"),
    "real10y": ("Rates", -1, "10Y real"),
    "ust10y_6m_chg": ("Rates", -1, "10Y 6m change"),
    "ust2y_minus_ff": ("Rates", -1, "2Y − Fed funds"),
    "cpi_yoy": ("Rates", -1, "CPI YoY"),
    "curve_10y2y": ("Rates", +1, "10Y−2Y slope (steeper = risk-on)"),
    "breakeven10y": ("Rates", -1, "10Y breakeven"),
    # Fundamentals
    "rev_yoy": ("Fundamentals", +1, "Revenue YoY"),
    "opinc_yoy": ("Fundamentals", +1, "Op. income YoY"),
    "op_margin": ("Fundamentals", +1, "Operating margin"),
    "op_margin_chg": ("Fundamentals", +1, "Op. margin 4Q change"),
    "fcf_margin": ("Fundamentals", +1, "FCF / revenue"),
    "capex_to_rev": ("Fundamentals", -1, "Capex / revenue (AI spend drag)"),
    "capex_to_ocf": ("Fundamentals", -1, "Capex / OCF"),
    "gaap_vs_core": ("Fundamentals", -1, "|GAAP−Core| quality gap"),
    "share_chg_yoy": ("Fundamentals", -1, "Share count YoY (dilution)"),
    # CrossAsset
    "gold_ret_63": ("CrossAsset", -1, "Gold 3m return (risk-off)"),
    "tlt_ret_63": ("CrossAsset", -1, "TLT 3m (duration bid)"),
    "hyg_ief": ("CrossAsset", +1, "HYG/IEF credit risk appetite"),
    "spx_vs_200dma": ("CrossAsset", +1, "SPX / 200dma − 1"),
    "ndx_vs_200dma": ("CrossAsset", +1, "NDX / 200dma − 1"),
    "vix": ("CrossAsset", -1, "VIX level"),
    "vix_chg_21": ("CrossAsset", -1, "VIX 1m change"),
    "dxy_ret_63": ("CrossAsset", -1, "USD 3m return"),
    "oil_ret_63": ("CrossAsset", +1, "Oil 3m (growth pulse)"),
    "xlk_rs_63": ("CrossAsset", +1, "XLK vs SPX 3m RS"),
    "nfci": ("CrossAsset", -1, "Chicago NFCI (tighter = worse)"),
    # PriceSent
    "dd_from_peak": ("PriceSent", +1, "Drawdown from peak (deeper = better entry)"),
    "dist_200dma": ("PriceSent", -1, "Price / 200dma − 1 (overextended)"),
    "mom_63": ("PriceSent", +1, "63d momentum"),
    "mom_252": ("PriceSent", +1, "252d momentum"),
    "vol_21": ("PriceSent", -1, "21d realized vol"),
}

CATEGORIES = ["Valuation", "Rates", "Fundamentals", "CrossAsset", "PriceSent"]

HORIZONS = {
    "3M": 63,
    "6M": 126,
    "12M": 252,
    "36M": 756,
}

DRAWDOWN_LEVELS = [-0.15, -0.25, -0.30, -0.35, -0.40, -0.50]
