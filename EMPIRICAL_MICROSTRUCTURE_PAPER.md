# Empirical Microstructure of On-Chain Perpetual Markets and Multi-Domain Exogenous Signals: Consensus Latency Asymmetry (730 ms), L4 Wallet Taxonomy Across 8.52M Fills, and Open Null-Result Benchmarks Across 2,853 Signal-Asset Pairs

> オンチェーン無期限先物市場のマイクロストラクチャと多分野外生シグナルの実証研究：730ms合意遅延の非対称性、852万約定・9.5万ウォレットL4分類、および地球9分野×318銘柄（2,853ペア・無相関Null結果含む）の公開再現ベンチマーク

- **Author**: APEX Microstructure Research Collective
- **Publication Date**: 2026-12-24
- **DOI**: Pending Zenodo / DataCite archive registration
- **PDF**: https://apex-headless-oracle.apex-micro-oracle.workers.dev/paper.pdf
- **HTML (Google Scholar Meta)**: https://apex-headless-oracle.apex-micro-oracle.workers.dev/paper
- **Hugging Face Dataset**: https://huggingface.co/datasets/apexmicro/hyperliquid-l4-microstructure-benchmarks
- **CITATION.cff**: https://raw.githubusercontent.com/apex-micro-oracle/hl-l4-microstructure-oracle/main/CITATION.cff

## Abstract

We present an empirical, fully reproducible study of on-chain perpetual futures microstructure and multi-domain exogenous open signals. Across 8.52M+ Hyperliquid L4 fills and 95,000+ classified non-PII wallets, consensus round-trip latency from Tokyo measures 619-993ms (p50=730ms, p90=940ms) versus 0.5ms CloudFront TCP and 1.7-3.5ms Tokyo Maker posting. An initial 43-cycle live autopsy (4W-39L) reveals a 40.0% thin-spread single-leg miss rate. Separating FX revaluation drift lifts the live pure-trading gate to PF 1.66-2.11, while Tokyo Pure-JPY Cross OOS reversion reaches 73.25%-76.04% versus -0.93 bps on overseas-led waves. Finally, we openly publish 2,853 signal-asset pairs spanning 9 zero-cost exogenous domains x 318 coins — including 2,617 initial baseline uncorrelated null pairs — to eliminate publication and survivorship bias.

### 要旨（日本語）

本研究は、オンチェーン無期限先物市場のマイクロストラクチャと多分野外生オープンデータの完全再現可能な実証研究である。Hyperliquid L4の852万超の約定と95,000超の非個人ウォレット分類に加え、東京→L1合意往復遅延が619-993ms（中央値730ms・p90 940ms）であるのに対し、CloudFront TCP 0.5ms・東京Maker 1.7-3.5msという物理非対称性を計測した。初期43サイクル実戦検死（4勝39敗・薄サヤ片足40.0%取逃）から為替ドリフト分離式を導き、純取引ゲートをPF 1.66-2.11へ引き上げたほか、東京純円クロスOOS平均回帰率73.25%-76.04%（海外主導時-0.93 bps）を確認した。さらに生存バイアス排除のため、地球9分野×318銘柄（2,853ペア・初期ベースライン無相関Null 2,617件含む）を公開する。

## 1. L4 Wallet Taxonomy (8.52M+ Fills, 95,000+ Wallets)

- Fills analyzed: `8,520,000+`
- Classified non-PII wallets: `95,000+`
- Archetypes (5): `PASSIVE_MM_MAKER`, `SNIPER_TAKER_PRO`, `ARB_FUNDING_HARVESTER`, `CLOCK_SYNC_BOT`, `HERD_COPY_CLUSTER`
- L4 Sniper Cloak calm uptime: `93.8%`
- Severe adverse markout reduction: `1.62x`

## 2. Consensus Latency Physics & 43-Cycle Autopsy

| Metric | Value |
| --- | --- |
| Tokyo to HL L1 Consensus RTT | `619-993ms` (p50=`730ms`, p90=`940ms`) |
| CloudFront TCP / Tokyo Maker | `0.5ms` / `1.7-3.5ms` |
| Initial Live Autopsy | `43` cycles (`4W-39L`) |
| Thin-Spread Single-Leg Miss Rate | `40.0%` |
| FX Separation Formula | `pure_trading_pnl_jpy = total_realized_pnl_jpy - fx_revaluation_pnl_jpy` |
| Live Pure-Trading Gate PF | `1.66-2.11` |
| Tokyo Pure-JPY OOS Reversion | `73.25%-76.04%` (vs `-0.93 bps`) |

## 3. GAIA 9-Domain x 318 Perpetual Coins Null-Result Benchmark (2,853 Pairs)

- Total exported pairs: `2853`
- Initial baseline null cohort: `2617`
- Live matrix counts: `CONFIRMED_CAUSAL_LINK=35`, `CANDIDATE_COMPOSITE_HINT=404`, `UNCORRELATED_NULL_RESULT=2414`

| Domain ID | Exogenous Source | License | Flagship Assets |
| --- | --- | --- | --- |
| `d1_noaa_gfs_energy` | NOAA GFS Weather & HDD/CDD Energy | US Public Domain (17 U.S.C. § 105) | xyz:NG, xyz:CL, BTC |
| `d2_ai_model_viral` | Open AI Model Velocity | CC-BY-4.0 / Public Metadata API | xyz:NVDA, RENDER, TAO |
| `d3_global_outage_cloud` | Global Cloud Outage Telemetry | Public Status Feeds (Aggregated) | xyz:CLOUD, ETH, SOL |
| `d4_usgs_seismic_geofence` | USGS Earthquake Geofence | US Public Domain (CC0 Equivalent) | xyz:TSM, xyz:COPPER, xyz:NVDA |
| `d5_steam_gaming_ccu` | Steam Gaming CCU | Aggregated Non-Personal Statistics | IMX, RON, GALA |
| `d6_openfda_pharma` | openFDA Pharmaceutical Approvals & Recalls | US Public Domain (CC0) | xyz:LLY, xyz:NVO, xyz:XBI |
| `d7_federal_register_macro` | US Federal Register Macro Filings | US Public Domain (CC0) | BTC, xyz:XYZ100, xyz:GOLD |
| `d8_polygon_prediction_fx` | Polygon Prediction Markets & Weekend FX | Public On-Chain Read-Only Data | BTC, ETH, xyz:USDJPY |
| `d9_edinet_sec_edgar_filings` | Japan FSA EDINET (PDL 1.0) & US SEC EDGAR Statutory Filings | PDL 1.0 (Japan FSA) & US Public Domain (SEC) | xyz:EWJ, xyz:NVDA, xyz:TSM |

## 4. Reproducibility & BibTeX

```bash
pip install apex-hl-oracle
curl -s -A "apex-hl-oracle/1.2" https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/paper
```

```bibtex
@article{apex2026microstructure,
  title = {Empirical Microstructure of On-Chain Perpetual Markets and Multi-Domain Exogenous Signals: Consensus Latency Asymmetry (730 ms), L4 Wallet Taxonomy Across 8.52M Fills, and Open Null-Result Benchmarks Across 2,853 Signal-Asset Pairs},
  author = {APEX Microstructure Research Collective},
  year = {2026},
  month = {dec},
  url = {https://apex-headless-oracle.apex-micro-oracle.workers.dev/paper},
  note = {Code and open benchmarks: https://github.com/apex-micro-oracle/hl-l4-microstructure-oracle (MIT License)},
}
```

## 5. Compliance & Neutrality

Strictly descriptive empirical research and reproducible open-benchmark documentation provided AS-IS under the MIT License (investment_advice: false, trading_signal: false, personalized_recommendation: false, profit_guarantee: false, dry_run_default: true).
