# SlotHeatMap (`slotheatmap.com`) — Regulated Online Slot RTP Open Dataset & MCP Server

[![Blood Suckers RTP](https://slotheatmap.com/badges/slots/blood-suckers.svg)](https://slotheatmap.com/slots/blood-suckers/)
[![Lottomart UK Audit](https://slotheatmap.com/badges/operators/lottomart-uk.svg)](https://slotheatmap.com/operators/lottomart-uk/)
[![Mecca Games UK Audit](https://slotheatmap.com/badges/operators/mecca-games-uk.svg)](https://slotheatmap.com/operators/mecca-games-uk/)

> **Independent Primary-Source Open Dataset (CC BY 4.0):** **608 exact online slot editions** and **3,056 clickable dated operator URLs** audited across **17 domestically regulated casino portals** in **5 countries** (USA NJ/PA, United Kingdom UKGC, Canada Ontario & Alberta, Sweden, Denmark). Theoretical base-game RTP only — zero simulated spins, zero affiliate links, unaffiliated with unrelated live or hot/cold payout sites.

## Headline December 2026 Findings
1. **UKGC Post-40% Remote Gaming Duty Cuts:** Across 4 UKGC operators (**Mecca Games UK**, **MrQ UK**, **PlayOJO UK**, **Lottomart UK**), **79.7% of Lottomart UK's 222 audited slots sit below 95.0% RTP — and 87 (39.2%) drop below 93.0%** (`9k Yeti` 90.50% vs 97.0% = `6.50 pp`; `Big Bass Bonanza` 92.05% vs 96.71% = `4.66 pp`). *Blood Suckers* spans **7.96 pp inside the UK alone** (98.00% Mecca UK → 92.04% Lottomart UK → 90.04% PlayOJO UK base RTP, ~5× theoretical house edge).
2. **Sweden State vs. Commercial Split (`156` Matched Pairs):** Commercial **bwin Sweden** beats state-owned **Svenska Spel** by up to **+3.93 pp** (*Blood Suckers* 98.0% vs 94.07%; *Reactoonz* 96.51% vs 94.51%; *Book of Dead* 96.21% vs 94.25%).
3. **USA Same-Brand State-Line & Intra-NJ Splits:** **15 matched Borgata NJ vs PA pairs** split by up to 2.00 pp (including 4 PA-higher reversals), while **Wheel of Fortune NJ** lists *Twin Spin* at 92.02% vs Borgata NJ 96.55% (**4.53 pp inside NJ alone**).
4. **Canada Multi-Province Spreads:** Ontario (**OLG**, **BetMGM ON**, **Spin Genie ON**, **Betty.ca**) vs Alberta (**PlayAlberta AGLC**) expose multi-tier staircases alongside 91% reduced Ontario builds.

## Machine-Readable Public API (No Auth · CORS `*`)
- **OpenAPI 3.1 Spec:** `https://slotheatmap.com/openapi.json`
- **RFC 9727 API Catalog:** `https://slotheatmap.com/.well-known/api-catalog`
- **All Slots Compact Index:** `https://slotheatmap.com/data/slots-index.json`
- **Single Slot Lookup:** `https://slotheatmap.com/data/slots/{slug}.json`
- **All 17 Regulated Casinos:** `https://slotheatmap.com/data/operators-index.json`
- **LLM / Agent Summary:** `https://slotheatmap.com/llms.txt` · `https://slotheatmap.com/llms-full.txt`

## Archival Mirrors & Permanent DOI
- **CERN / Zenodo Permanent DOI:** [`10.5281/zenodo.25831040`](https://doi.org/10.5281/zenodo.25831040) ([Zenodo Record](https://zenodo.org/records/25831040))
- **OpenAlex Academic Record:** [`W7255370155`](https://openalex.org/W7255370155)
- **Hugging Face Datasets:** [`slotheatmap/regulated-slot-rtp-dataset`](https://huggingface.co/datasets/slotheatmap/regulated-slot-rtp-dataset)
- **Kaggle Datasets:** [`slotheatmap/regulated-online-slot-rtp-dataset-2026`](https://www.kaggle.com/datasets/slotheatmap/regulated-online-slot-rtp-dataset-2026)
- **Canonical Web Reference & Press Pack:** [`https://slotheatmap.com/press/`](https://slotheatmap.com/press/)
- **Interactive API Reference:** [`https://slotheatmap.com/api/`](https://slotheatmap.com/api/)

## Included in This Repository
- `data/` — Full UTF-8 CSVs (`uk-rtp.csv`, `usa-rtp.csv`, `canada-rtp.csv`, `global-rtp.csv`, `operator-rtp.csv`, `ontario-listings.csv`, `rtp-months.csv`) + JSON indices.
- `charts/` — 16 publication-grade 2560×1440 Light & Dark PNG + SVG charts (8 studies × Light/Dark × PNG/SVG, CC BY 4.0).
- `mcp_server/slotheatmap_mcp.py` — Zero-dependency Python stdio MCP server for Claude, Cursor & AI agents.
- `notebooks/slotheatmap-uk-us-ca-se-rtp-eda-2026.ipynb` — Ready-to-run Kaggle / Jupyter EDA notebook.
- `examples/query_slotheatmap_api.py` — 15-line Python API quickstart.

## Attribution & License
Original compilation, schema, charts, notebook, and MCP server licensed under **CC BY 4.0** (`SlotHeatMap`, https://slotheatmap.com/). Base game names adapted from `slot.report` (CC BY 4.0). Third-party operator figures remain credited to their linked primary regulator/operator sources.
