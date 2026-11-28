# GOOGL（Alphabet Class A）多因子研究報告

**結論先行｜投資期限 3–5 年｜報告日：2026-11-28**

> 對象：對沖基金經理。非投資建議。單一名股 backtest，樣本事件少，勿過度擬合。

---

## 0. 數據新鮮度警告

| 系列 | 數值 | 截至 | 狀態 |
|------|------|------|------|
| GOOGL 收市 | **$274.96** | 2026-11-27 | OK（昨收；今日週末） |
| SPX / NDX / VIX / Gold(GLD) / Oil / DXY | 見下節 | 2026-11-27 | OK |
| 10Y UST / real 10Y / 2Y（FRED） | 4.85% / 2.73% / 4.61% | 2026-11-25 | OK（≤3 交易日） |
| Fed funds (DFF) | 3.88% | 2026-11-26 | OK |
| Breakeven 10Y | 2.15% | 2026-11-27 | OK |
| **CPI (月頻)** | 337.5 index | **2026-10-01** | **預期性滯後（月頻）** |
| **NFCI (週頻)** | −0.44 | **2026-11-20** | **>3 交易日；週頻更新** |

市況報價交叉驗證：11/27 名義 10Y 約 **4.94%**、real 10Y **2.79%**（Treasury 當日），FRED 檔案仍停在 11/25 的 4.85% / 2.73%——方向一致，點位略滯後。報告內因子用 FRED 序列；敘事用 11/27 市況。

---

## 結論（回答 6 問）

### 1) 綜合評分歷史百分位與各類加減分

- **綜合 z = −0.50｜歷史百分位 ≈ 4%**（expanding，min 504 日）→ 歷史極少見的「壓力區」組合。
- **Valuation +0.29（唯一加分）**：Core P/E、1/P/S、earnings yield−rates 等偏便宜。
- **Rates −0.95**：實質利率／名義 10Y 偏高，成長股折現承壓。
- **Fundamentals −1.13**：AI capex／FCF 惡化、質量與增長動能因子偏弱（capex 強度）。
- **CrossAsset −0.33 / PriceSent −0.40**：風險偏好與動能未全面修復；回撤深度有緩衝但未抵銷。

**解讀：** 這是「估值開始有吸引力，但利率＋FCF／capex 基本面仍在懲罰」的典型 AI-capex 中段 setup——**不是無腦抄底分數**。

### 2) 現價隱含：Core EPS 增長 × 離場 P/E → 5 年年化

口徑：**Core EPS** = TTM Operating Income × (1−21%) / diluted shares（剝離 OI&E／投資收益扭曲）。  
現價 $274.96 → **Core EPS ≈ $9.73｜Core P/E ≈ 28.3×**（約歷史 **P25**）。

| Core EPS 年增 \ 離場 P/E | 12× | 15× | 18× | 20× | 22× | 25× | 28× |
|-------------------------|-----|-----|-----|-----|-----|-----|-----|
| 5% | −11.5% | −7.5% | −4.1% | −2.0% | −0.1% | 2.4% | 4.8% |
| 8% | −9.0% | −4.9% | −1.3% | 0.8% | 2.7% | 5.4% | 7.8% |
| 10% | −7.3% | −3.1% | 0.5% | 2.6% | 4.6% | 7.3% | 9.8% |
| 12% | −5.6% | −1.3% | 2.3% | 4.5% | 6.5% | 9.3% | 11.8% |
| 15% | −3.1% | 1.3% | 5.1% | 7.3% | 9.4% | 12.2% | 14.8% |
| 18% | −0.6% | 4.0% | 7.8% | 10.1% | 12.2% | 15.1% | 17.8% |

**Street NTM EPS $15.30（Yahoo，截至 2026-11-27）對照：** 若離場 18–22×、增長 10–12%，5Y 年化約 **10–17%**——市場共識更樂觀，因 NTM 已嵌入成長且未用偏緊的 Core trailing。

**隱含信念：** 要以 Core 口徑賺到雙位數年化，需要 **高個位數～雙位數 Core EPS 增長 + 離場倍數不崩到 ≤18×**；若 AI 折舊與 capex 把 Core 增長壓到 ≤8% 且倍數壓到 15×，現價 5Y 報酬接近零／負。

### 3) 價格地圖（P/E 底部與回撤關鍵價）

| 錨點 | 價格 | 含義 |
|------|------|------|
| 現價 | **$274.96** | 2026-11-27 收市 |
| 52 週／研究樣本峰值 | **$402.12** | 現回撤 **−31.6%** |
| Core P/E P25 隱含 | **~$273** | 約在現價（Core 已至歷史便宜四分位） |
| Core P/E P10 隱含 | **~$133** | 深度估值底部（危機／結構破壞級） |
| −15% / −25% / −30% from peak | $342 / $302 / $281 | −30% 已觸及 |
| −35% / −40% / −50% from peak | **$261 / $241 / $201** | 下一分批區 |

GAAP trailing P/E **~14.3×**（EPS TTM ~$19.2）**嚴重受投資收益／OI&E 扭曲**——決策請用 Core／Street forward（~18×），不用 GAAP trailing。

### 4) 分批進場框架 + 基本面加碼條件

| tranche | 觸發 | 建議權重（目標倉=100%） |
|---------|------|------------------------|
| T1 | 現價區（−30%～−32% dd，Core≈P25） | 15–25% |
| T2 | −35% peak（~$261）或 Core P/E ≤ P20 | +20–25% |
| T3 | −40%（~$241）且 **Cloud 營收仍雙位數＋Search 未結構失速** | +25–30% |
| T4 | −50% 或 Core≤P10，**僅當** Ads ROI／Cloud backlog 未崩 | 剩餘；否則改現金 |

**基本面加碼閘門（需同時滿足才把 T2+ 做滿）：**

1. TTM FCF 由負轉正或指引顯示 2027 FCF trough 可見  
2. Cloud 營收 YoY 維持強勁且 backlog 未大幅下修  
3. Search／YouTube ads 連續兩季不再大幅 miss consensus  
4. Capex／revenue 或 Capex／OCF 見頂回落（或 ROIC commentary 可驗證）

### 5) 監察觸發器

| 觸發 | 行動 |
|------|------|
| Real 10Y > 3.0% 且加速上行 | 暫停加碼；提高現金 |
| 單季 FCF < −$15B 且 Capex 指引再上修 | 減 T1；重估 AI ROIC |
| Search ads 連續 2 季 miss >3% | 下調成長假設；延後 T3 |
| Cloud backlog QoQ 轉負 | Thesis review |
| VIX > 30 且 GOOGL dd 同步擴大 | 可執行 T2（若閘門仍過） |
| Core P/E 回到 >P50 且分數百分位 >70% | 停止加碼／考慮 trim |

### 6) 與歷史相似大跌的最大不同

**相似：** 現回撤 −32% 接近 **2022 升息殺估值** analogs（Core P/E ~28–32×）；當時 12M 前瞻中位多為正報酬。

**最大不同（2026）：**

1. **驅動是 AI capex／FCF 與 Search AI 變現摩擦，不是單純 Fed 急速升息**（雖 real yield 仍高）。  
2. **Cloud 已是增長主引擎**（Q3 Cloud +103% 至 $30.7B，backlog $561B）——2022 時 Cloud 權重遠小。  
3. **負 FCF 是政策選擇（投資），不是需求崩潰**；但 2027 Capex「顯著更高」使 trough 尚未定價完成。  
4. **反壟斷救濟已落地執行中**（預設綁定限制、資料／syndication 義務），結構性分銷風險與 2022 不同。  
5. GAAP 盈餘含大型股權投資波動（如 SpaceX mark），**必須用 Core**。

---

## 1. 現況事實（附來源）

### 1.1 最新財報（Q3 2026，公布 2026-10-28）

來源：[SEC Exhibit 99.1](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000080/googexhibit991q32026.htm)｜[IR 電話會](https://abc.xyz/investor/events/event-details/2026/2026-Q3-Earnings-Call-2026-Ujou16CTw9/default.aspx)｜[CNBC](https://www.cnbc.com/2026/10/28/alphabet-googl-earnings-q3-2026.html)

| 項目 | 公布 | vs 預期（LSEG） |
|------|------|-----------------|
| Revenue | **$127.6B**（+25% YoY） | ~$128.2B → **miss** |
| GAAP EPS | **$2.12** | — |
| Adj. EPS | **$2.67** | ~$3.02 → **miss** |
| Google Services | $96.3B（+11%） | Search & other $63.4B（+12%） |
| Google Cloud | **$30.7B（+103%）** | backlog **$561B**；Cloud OM 36.2% |
| Op. income | $40.6B（+30%）；OM 31.8% | — |
| CapEx | $51.4B（季） | FY26 維持 **$195–205B**；2027「顯著更高」 |
| FCF | 季 **−$9.1B**；TTM **$19.7B** | 季 FCF 遠差於 ~−$2.7B 預期 |

指引重點：Q4 Search 高基期；Cloud 用第三方算力 → 近端 margin headwind；TPU systems 銷售續放大。

### 1.2 財報後股價與分析師

- 2026-10-29：**約 −13%**，史上最差單日，市值蒸發約 $500B（[CNBC](https://www.cnbc.com/2026/10/29/alphabet-google-microsoft-msft-shares-today-earnings.html)、[NBC](https://www.nbcnews.com/business/markets/alphabet-google-stock-ai-advertising-rcna606322)）。  
- 敘事：Search miss + AI Mode 廣告密度疑慮 + 負 FCF／2027 capex 恐懼。  
- 其後至 11/27 收 **$274.96**，距高點仍約 −32%；目標價共識仍偏多但有下修潮。

### 1.3 目標價／EPS／Forward P/E（截至約 2026-11-27）

| 指標 | 數值 | 來源 |
|------|------|------|
| 均價目標 | **~$395**（中位 ~$388.5；區間 $300–$500） | [StockAnalysis / S&P Global](https://stockanalysis.com/stocks/googl/forecast/) |
| Yahoo mean target | $395.11 | yfinance `targetMeanPrice` |
| Trailing P/E | ~14.4× | Yahoo（**含投資收益，慎用**） |
| Forward P/E | **~18.0×**；fwd EPS ~$15.30 | Yahoo |
| 評級 | Strong Buy 傾向（約 54 buy / 6 hold） | 同上 |

近期动作示例：Evercore $435（11/24）、JPM $375（11/20）、UBS Hold $320（11/18）——[StockAnalysis](https://stockanalysis.com/stocks/googl/forecast/)。

### 1.4 利率／Fed／金／債／風險情緒（截至 2026-11-27）

| 指標 | 水準 | 來源 |
|------|------|------|
| 10Y | ~4.94%（FRED 檔 4.85% @11/25） | [GibCap](https://gibcap.com/market-dashboard/) / FRED DGS10 |
| Real 10Y | ~2.79% | 同上 / DFII10 |
| Fed funds | 3.88% effective；目標區間約 3.75–4.00% | FRED DFF / [H.15](https://www.federalreserve.gov/releases/h15/) |
| VIX | **23.81** | Yahoo |
| Gold | ~$3,650–3,668/oz；GLD $334.4 | 市況彙編 / Yahoo |
| WTI | $83.08 | Yahoo CL=F |
| DXY | 104.01 | Yahoo |
| SPX | 7,297（+1.6% 日） | Yahoo |

### 1.5 競爭／監管／事件

- **AI 競爭：** OpenAI／Anthropic／MSFT 生態；Search AI Mode 與廣告變現仍在實驗（財報電話會）。  
- **反壟斷：** Search 案 Final Judgment 限制預設綁定，要求 index／user-data／syndication 對合格競爭者開放；2026 合規報告顯示資料共享系統仍在建置（[DOJ judgment](https://www.justice.gov/atr/media/1421546/dl)；[合規追蹤](https://www.itechguides.com/us-v-google-search-antitrust-trial-august-2026-updates/)）。  
- **特別：** Q3 OI&E 大幅負向（股權投資未實現虧損）；EC fine 現金支付影響 OCF／FCF。

### 1.6 同業估值（收市 2026-11-27，Yahoo）

| Ticker | 價格 | Trailing P/E | Forward P/E | Mean target |
|--------|------|--------------|-------------|-------------|
| **GOOGL** | 274.96 | 14.4 | **18.0** | 395 |
| MSFT | 492.85 | 25.7 | 20.3 | 637 |
| META | 628.96 | 20.8 | 17.7 | 843 |
| AMZN | 254.12 | 20.5 | 23.3 | 326 |
| AAPL | 358.54 | 39.9 | 33.9 | 346 |

GOOGL forward P/E 低於 MSFT／AMZN／AAPL，接近 META；**折價部分反映 FCF／Search 疑慮，而非單純便宜**。

---

## 2. 方法摘要

- **標的／CIK：** GOOGL；SEC `0001652044` + legacy Google Inc `0001288776`  
- **因子：** 39 個，五類等權 → 綜合分；符號 **事前**依經濟直覺（見 `config.py`）；本次 **無事後因 IC 改符號**  
- **處理：** lag 1 日；expanding z（min 504，clip ±3）  
- **數據：** Yahoo 價；FRED 宏觀；SEC companyfacts PIT（filed date）  
- **對照：** walk-forward Ridge（僅 benchmark）；單名股 quintile 非單調屬預期限制

腳本：`fetch_data.py` → `build_fund.py` → `build_features.py` → `analysis.py`–`analysis4.py` → `make_figs.py`

---

## 3. 回測要點

### 3.1 單因子 IC（12M）

估值類穩居前列：`ps_inv`、`fcf_yield`／`fcf_margin`、`gaap_pe_inv`、`core_pe_inv` 的 12M IC 約 **0.31–0.60**，前後半多同號。  
利率：高 real yield／陡峭曲線相關偏負（與成長股邏輯一致）。  
動能（252d）IC 明顯為負——長動能在此樣本是反指標。

### 3.2 五分位（綜合分，12M）

Q1→Q5 非嚴格單調；Q4 平均前瞻較佳、Q5 反而較弱 → **等權綜合分有擁擠／非線性，Ridge／規則需謹慎**。長天期（36M）各分位 hit rate 皆高（牛市偏誤）。

### 3.3 回撤研究（首次觸及後 12M）

| 回撤 | n | 平均 12M | hit |
|------|---|----------|-----|
| −15% | 15 | +31% | 85% |
| −25% | 6 | +34% | 80% |
| −30% | 4 | +31% | 67% |
| −35%/−40% | 2 | 低個位數～+10% | 50% |
| −50% | 1 | +50% | 100% |

**n 很小**——僅作地圖，不作精確期望。

### 3.4 估值 × 價格壓力 2×2（12M）

便宜＋壓力區歷史平均前瞻優於昂貴＋平靜；但昂貴＋壓力亦有修復（反彈）。與「先估值、後時機」一致。

### 3.5 DCA（2015→今，月投）

Plain ≈ 3.91×；評分分層／回撤分層／混合 **未穩定跑贏** plain（單名＋等權分數限制）。實務上 **回撤分層較符合本輪 setup**。

---

## 4. 圖表索引

| # | 檔名 | 內容 |
|---|------|------|
| 1 | `figures/01_panorama.png` | 價格／綜合分／Core P/E 全景 |
| 2 | `figures/02_factor_ic.png` | 單因子 IC（12M） |
| 3 | `figures/03_quintiles.png` | 五分位 12M 報酬 |
| 4 | `figures/04_scoreboard.png` | 五類評分板 |
| 5 | `figures/05_valuation.png` | Core P/E 歷史分位 |
| 6 | `figures/06_dca.png` | DCA 對照 |
| 7 | `figures/07_return_matrix.png` | 5Y 年化矩陣（Core） |

---

## 5. 限制（誠實披露）

1. 單一名股、回撤事件樣本極少（−35% 以下 n≤2）。  
2. SEC 季度標籤偶有 YTD／frame 缺失，已做 decumulation，仍可能有殘差分位誤差。  
3. Core EPS 為 operating-income 代理，≠ 公司 adjusted EPS。  
4. 綜合分等權；quintile 非單調 → 不作機械 full-size 訊號。  
5. 無 13F／sell-side 即時修正 point-in-time（用公開 SEC＋Yahoo）。  
6. 幸存者與美股成長股長期上行偏誤抬高長期 hit rate。

---

## 6. 總括倉位觀點（3–5 年）

**偏多但分期：** Core 估值已到歷史便宜四分位、Cloud 證明 AI 變現，但 **實質利率偏高 + FCF trough 未確認 + Search AI 廣告密度** 使綜合分落在 ~4% 百分位。  
合適框架是 **T1 小倉建底倉，T2/T3 綁 FCF／Search 閘門**，而非一次買滿。  
關鍵假設：2027 Capex 高峰後 ROIC 仍顯著高於 WACC，且 Search 不被 AI 回答結構性抽走 ads。

---

*Pipeline 輸出目錄：`research/googl-multifactor/`。跑法：`python run_all.py`。*
