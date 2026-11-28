# GOOGL multifactor research

可重用單股多因子 pipeline（Yahoo + FRED + SEC EDGAR companyfacts）。

## Run

```bash
cd research/googl-multifactor
pip install -r requirements.txt
python run_all.py
```

## Layout

- `config.py` — ticker / CIK / peers / factor signs
- `fetch_data.py` → `build_fund.py` → `build_features.py`
- `analysis.py` … `analysis4.py` → `make_figs.py`
- `data/` CSVs · `figures/` 7 PNGs · `GOOGL_multifactor_report.md`

換標的時主要改 `config.py`（代號、CIK、同業、因子符號表）。
