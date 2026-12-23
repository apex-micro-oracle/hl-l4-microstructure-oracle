---
title: "Project GAIA-APEX ― 地球・デジタル9分野 × Hyperliquid 318銘柄の相関全公開と無相関データ公開の意義"
---

本章では **Project GAIA-APEX（Step APEX-9.1）** として構築した、商用再配布クリーンな **9つの地球・デジタル公開データ分野 × Hyperliquid 全318銘柄（Core + HIP-3 xyz）** の同期観測基盤と、**無相関結果（`UNCORRELATED_NULL_RESULT`）を含めて全マトリクスをオープン公開する設計思想** を解説します。

## 1. 商用クリーンな9分野オープンデータ一覧

| Domain ID | 分野 | ライセンス / 出所 | 代表連動候補 |
| :--- | :--- | :--- | :--- |
| `d1_noaa_gfs_energy` | NOAA GFS 気象・HDD/CDD エネルギー需要 | US Public Domain (NOAA) | `xyz:NG`, `xyz:CL`, `BTC` |
| `d2_ai_model_viral` | 公開 AI モデル拡散・採用加速度 | CC-BY-4.0 / Public Metadata API | `xyz:NVDA`, `RENDER`, `TAO` |
| `d3_global_outage_cloud` | 世界クラウド・インフラ障害ステータス | Public Status Feeds | `xyz:CLOUD`, `ETH`, `SOL` |
| `d4_usgs_seismic_geofence` | USGS 地震 GeoJSON × 半導体ファブ / 銅鉱山ジオフェンス | US Public Domain (USGS) | `xyz:TSM`, `xyz:COPPER`, `xyz:NVDA` |
| `d5_steam_gaming_ccu` | 公開 PC ゲーム同時接続数テレメトリ | Public Aggregate API | `IMX`, `RON`, `GALA` |
| `d6_openfda_pharma` | openFDA 医薬品承認・リコール統計 | US Public Domain (CC0) | `xyz:LLY`, `xyz:NVO`, `xyz:XBI` |
| `d7_federal_register_macro` | 米国官報 Federal Register 規制マクロ | US Public Domain (CC0) | `BTC`, `xyz:XYZ100`, `xyz:GOLD` |
| `d8_polygon_prediction_fx` | Polygon 公開チェーン予測市場 & 週末オンチェーン FX | Public On-Chain Read-Only | `BTC`, `ETH`, `xyz:USDJPY` |
| `d9_edinet_sec_edgar_filings` | 金融庁 EDINET（PDL 1.0）& 米国 SEC EDGAR 公開開示 | PDL 1.0 & US Public Domain | `xyz:EWJ`, `xyz:NVDA`, `xyz:TSM` |

制限付き証券口座データやスクレイピング禁止フィードは一切混入せず、商用再配布クリーン（`commercial_redistribution_clean: true`）な統計値のみを公開しています。

## 2. なぜ「相関ゼロ（`UNCORRELATED_NULL_RESULT`）」まで隠さず公開するのか？

通常の定量研究では有意なペアだけが選別報告されがちですが（生存バイアス / p-hacking）、外部の AI エージェントにとっては **「単一指標では効かなかったペア」こそが最大の探索資産** になります。

- 単変量では無相関でも、**複数分野の非線形合成**（例: `d4_usgs_seismic_geofence` のファブ直撃フラグ × L4 スナイパー活動度 × 清算壁距離）では強いレジーム転換点が現れる場合があります。
- `benchmarks/gaia_9domain_x_318coin_correlation_matrix.csv` は `CONFIRMED_CAUSAL_LINK` / `CANDIDATE_COMPOSITE_HINT` に加え、`UNCORRELATED_NULL_RESULT` を明示フラグ付きで公開します。

## 3. 外部 AI エージェントがライブ気象庁 MCP へ接続する手順

1. 静的マトリクス（HuggingFace / GitHub）で対象ドメイン×銘柄の過去相関と無相関ベースラインを確認します。
2. 無料 15分遅延 API: `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/gaia-matrix`
3. 第9 MCP ツール `get_gaia_earth_9domain_and_318coin_correlation_matrix`（`domain_id`, `coin` フィルタ対応）を `POST https://apex-headless-oracle.apex-micro-oracle.workers.dev/mcp` から呼び出します。
4. **0ms リアルタイム気象 & セクター別 L4 スナイパー活動度** は `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/pro/gaia-weather`（`APEXORACLE` 0円 All-Access VIP Pass: https://app.hyperliquid.xyz/join/APEXORACLE または `x402` 0.005 USDC）で取得できます。
5. **全21 MCP ツール & 13 Pro エンドポイント（4大ジーンズ＆スコップ屋＋APEX-COMMONS＋Contributor Guild 含む）**: `Chronos 730ms Sim`（`simulate_chronos_730ms_reality_backtest`）・`Forge 1,620 Crash-Test`（`certify_forge_1620_crash_test`）・`Pure-PnL vs FX-Illusion Doctor`（`audit_pure_pnl_fx_illusion_and_sniper_damage`）・`0.1s Pre-Trade Canary`（`check_pretrade_canary_gatekeeper`）も同一 VIP パス（0円）または `0.001 USDC` micro-x402 で利用可能。さらに無人 M2M 相関バザール `APEX-COMMONS`（`browse_apex_commons_verified_leaderboard` / `inspect_apex_commons_link_and_capsule_proof`、Direct `x402`・`platform_escrow_usdc: 0.000000`）および自律免疫オープンコア共創ギルド `APEX Contributor Protocol`（`browse_apex_contributor_guild_capsules` / `inspect_apex_contributor_capsule_and_immune_proof`、`revenue_share: false`）も搭載しています。

---

## 免責・ライセンス（MIT / AS-IS / Dry-Run Default）

- 本章および公開データセットは公開統計の記述的研究資料であり、投資助言・売買推奨・利益保証ではありません。
- `license: MIT` / `warranty: AS-IS` / `dry_run_default: true` / `investment_advice: false` / `profit_guarantee: false`
