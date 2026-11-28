#!/usr/bin/env python3
"""Produce 7 research figures with Noto Sans CJK TC."""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import numpy as np
import pandas as pd
import seaborn as sns

from config import DATA, FIGS, TICKER

FIGS.mkdir(parents=True, exist_ok=True)

# Prefer Noto Sans CJK TC
_FONT_CANDIDATES = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
]
_FONT_PATH = next((p for p in _FONT_CANDIDATES if Path(p).exists()), None)
if _FONT_PATH:
    fm.fontManager.addfont(_FONT_PATH)
    # TTC may register multiple; pick CJK TC family if present
    prop = fm.FontProperties(fname=_FONT_PATH)
    plt.rcParams["font.family"] = prop.get_name()
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.dpi"] = 140
plt.rcParams["savefig.dpi"] = 160
plt.rcParams["axes.facecolor"] = "#f7f5f2"
plt.rcParams["figure.facecolor"] = "#f7f5f2"
plt.rcParams["axes.grid"] = True
plt.rcParams["grid.alpha"] = 0.25


def _save(fig, name: str):
    path = FIGS / name
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    print(f"wrote {path}")


def fig1_panorama(panel, price):
    fig, axes = plt.subplots(3, 1, figsize=(12, 9), sharex=True, gridspec_kw={"height_ratios": [2, 1.2, 1.2]})
    ax = axes[0]
    ax.plot(price.index, price.values, color="#1f4e79", lw=1.2, label="GOOGL")
    ax.set_ylabel("價格 (USD)")
    ax.set_title("GOOGL 全景：價格／綜合評分／Core P/E")
    ax.legend(loc="upper left")

    ax = axes[1]
    ax.plot(panel.index, panel["composite"], color="#c45c26", lw=1.0)
    ax.axhline(0, color="gray", lw=0.8)
    ax.set_ylabel("綜合 z")

    ax = axes[2]
    ax.plot(panel.index, panel["core_pe"], color="#2a6f4e", lw=1.0)
    ax.set_ylabel("Core P/E")
    ax.set_xlabel("日期")
    _save(fig, "01_panorama.png")


def fig2_factor_ic(ic):
    fig, ax = plt.subplots(figsize=(11, 8))
    plot_df = ic.sort_values("IC_12M")
    colors = plot_df["IC_12M"].apply(lambda x: "#2a6f4e" if x > 0 else "#a33b2b")
    ax.barh(plot_df["factor"], plot_df["IC_12M"], color=colors)
    ax.axvline(0, color="black", lw=0.8)
    ax.set_xlabel("IC (12M forward return)")
    ax.set_title("單因子 Information Coefficient（12M）")
    _save(fig, "02_factor_ic.png")


def fig3_quintiles(q):
    q12 = q[q["horizon"] == "12M"].copy()
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(q12["quintile"].astype(str), q12["mean_fwd"] * 100, color="#1f4e79")
    ax.set_xlabel("評分五分位（1=低 → 5=高）")
    ax.set_ylabel("平均 12M 前瞻報酬 (%)")
    ax.set_title("綜合評分五分位報酬（12M）")
    for i, r in q12.iterrows():
        ax.text(str(int(r["quintile"])), r["mean_fwd"] * 100 + 0.5, f"{r['hit_rate']:.0%}", ha="center", fontsize=9)
    _save(fig, "03_quintiles.png")


def fig4_scoreboard(panel):
    latest = panel.dropna(subset=["composite"]).iloc[-1]
    cats = ["Valuation", "Rates", "Fundamentals", "CrossAsset", "PriceSent"]
    vals = [float(latest[c]) for c in cats]
    fig, ax = plt.subplots(figsize=(8, 5))
    colors = ["#2a6f4e" if v > 0 else "#a33b2b" for v in vals]
    ax.barh(cats, vals, color=colors)
    ax.axvline(0, color="black", lw=0.8)
    ax.set_xlabel("類別 z-score")
    pct = float(latest["composite_pct"])
    ax.set_title(f"評分板：綜合 z={latest['composite']:.2f}｜歷史百分位 {pct:.0%}")
    _save(fig, "04_scoreboard.png")


def fig5_valuation(panel, price):
    fig, ax = plt.subplots(figsize=(10, 5))
    pe = panel["core_pe"].dropna()
    ax.plot(pe.index, pe.values, color="#2a6f4e", lw=1.2, label="Core P/E")
    for q, ls in [(0.1, "--"), (0.25, ":"), (0.5, "-.")]:
        ax.axhline(pe.quantile(q), color="gray", ls=ls, lw=0.9, label=f"P{int(q*100)}={pe.quantile(q):.1f}")
    ax.scatter([pe.index[-1]], [pe.iloc[-1]], color="#c45c26", zorder=5, s=40, label=f"現況 {pe.iloc[-1]:.1f}x")
    ax.set_ylabel("Core P/E")
    ax.set_title("估值位置（Core P/E 歷史分位）")
    ax.legend(loc="upper left", fontsize=8)
    _save(fig, "05_valuation.png")


def fig6_dca(dca):
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(dca["strategy"], dca["mult"], color=["#6b7280", "#1f4e79", "#2a6f4e", "#c45c26"])
    ax.set_ylabel("期末財富 / 投入本金")
    ax.set_title("DCA：plain vs 評分／回撤／混合（2015→今）")
    for i, r in dca.iterrows():
        ax.text(i, r["mult"] + 0.02, f"{r['mult']:.2f}x", ha="center", fontsize=9)
    _save(fig, "06_dca.png")


def fig7_matrix(piv):
    fig, ax = plt.subplots(figsize=(9, 5.5))
    data = piv.astype(float) * 100
    sns.heatmap(
        data,
        annot=True,
        fmt=".1f",
        cmap="RdYlGn",
        center=8,
        ax=ax,
        cbar_kws={"label": "5Y 年化報酬 (%)"},
    )
    ax.set_xlabel("離場 Core P/E")
    ax.set_ylabel("Core EPS 年化增長")
    ax.set_yticklabels([f"{float(i):.0%}" for i in piv.index], rotation=0)
    ax.set_title("現價隱含：增長 × 離場 P/E → 5 年年化報酬")
    _save(fig, "07_return_matrix.png")


def main():
    print("=== make_figs ===")
    panel = pd.read_csv(DATA / "panel.csv", index_col=0, parse_dates=True)
    px = pd.read_csv(DATA / "prices.csv", index_col=0, parse_dates=True)
    ic = pd.read_csv(DATA / "ic_table.csv")
    q = pd.read_csv(DATA / "quintiles.csv")
    dca = pd.read_csv(DATA / "dca_results.csv")
    piv = pd.read_csv(DATA / "return_matrix_5y_pivot.csv", index_col=0)

    fig1_panorama(panel, px[TICKER])
    fig2_factor_ic(ic)
    fig3_quintiles(q)
    fig4_scoreboard(panel)
    fig5_valuation(panel, px[TICKER])
    fig6_dca(dca)
    fig7_matrix(piv)
    print("done make_figs")


if __name__ == "__main__":
    main()
