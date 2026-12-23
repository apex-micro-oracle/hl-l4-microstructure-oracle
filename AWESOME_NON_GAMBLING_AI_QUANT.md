# Awesome Non-Gambling Structural AI Quant & Software Engineer Wealth Map

> 非ギャンブル構造運用＆エンジニアの第3の資産運用 Awesome比較教科書

- **License / Warranty**: `MIT` / `AS-IS` / `dry_run_default: true` (`investment_advice: false`, `trading_signal: false`)
- **Zero-Dependency SDK**: `pip install apex-hl-oracle` (`apex-hl-oracle==1.2.0`, **21 Remote MCP tools**)
- **Free Textbook PDF**: https://apex-headless-oracle.apex-micro-oracle.workers.dev/open-textbook.pdf
- **Free EPUB 3.0**: https://github.com/apex-micro-oracle/hl-l4-microstructure-oracle/releases/latest/download/open-apex-third-way-structural-ai-quant.epub
- **Empirical Microstructure Paper**: https://apex-headless-oracle.apex-micro-oracle.workers.dev/paper ([PDF](https://apex-headless-oracle.apex-micro-oracle.workers.dev/paper.pdf))

## 1. Four-Axis Comparison Map (Software Engineer x Personal Wealth)

| Axis | Focus | Engineering Edge | Directional Gambling | Drawdown Profile |
| --- | --- | --- | --- | --- |
| `AXIS-1-PASSIVE-INDEX-BETA` | Long-Term Passive Index Investing (NISA / Global Equity Index) | `NONE` | `false` | -30% to -50% |
| `AXIS-2-SELF-HOSTED-PORTFOLIO-LEDGERS` | Self-Hosted Wealth Ledgers & Rebalance Optimizers (Ghostfolio / Beancount / Ledger) | `ACCOUNTING_AND_VISIBILITY` | `false` | Matches underlying holdings |
| `AXIS-3-STRUCTURAL-MARKET-NEUTRAL-MCP` | Third Way: Structural Market-Neutral Automation via Code, Statutory Open Data & Remote MCP (Open-APEX) | `HIGH_SYSTEMS_PHYSICS` | `false` | Bounded by 6 deterministic safety valves |
| `AXIS-4-DIRECTIONAL-GAMBLING-ANTIPATTERN` | Excluded Anti-Patterns: Directional Prediction Bots, Naive Thin-Spread Takers & FX-Drift Illusion | `NEGATIVE_EXPECTANCY` | `true` | Unbounded tail risk |

### AXIS-1-PASSIVE-INDEX-BETA — Long-Term Passive Index Investing (NISA / Global Equity Index)
- **JA**: 長期インデックス積立（NISA・全世界株式ベータ） — 開発スキル不要の堅実な長期基盤だが、株式市場下落局面で -30%〜-50% のベータ変動をそのまま被り、エンジニア固有の実装優位は活かせない。
- **EN**: Reliable multi-decade baseline requiring zero coding skill, but exposes capital to 100% global equity beta drawdowns (-30% to -50%) and offers zero engineering edge.
- **Best role**: Core tax-advantaged long-horizon savings layer.

### AXIS-2-SELF-HOSTED-PORTFOLIO-LEDGERS — Self-Hosted Wealth Ledgers & Rebalance Optimizers (Ghostfolio / Beancount / Ledger)
- **JA**: セルフホスト資産台帳・リバランス最適化（Ghostfolio / Beancount / Ledger） — Ghostfolio やプレーンテキスト複式簿記 Beancount/Ledger、税・乖離リバランス計算機など、資産管理の透明性を飛躍的に高める不可欠なOSS基盤。ただし単体では市場構造の超過収益は生み出さない。
- **EN**: Indispensable open-source accounting, multi-currency reconciliation, and drift/tax rebalancing tools (e.g., Ghostfolio, plain-text Beancount/Ledger, CVX rebalancers). They dramatically improve personal finance hygiene yet generate zero market-structure alpha.
- **Best role**: Source-of-truth bookkeeping, tax-lot visibility, and portfolio drift tracking.

### AXIS-3-STRUCTURAL-MARKET-NEUTRAL-MCP — Third Way: Structural Market-Neutral Automation via Code, Statutory Open Data & Remote MCP (Open-APEX)
- **JA**: 第3の道：コード×法定オープンデータ×リモートMCPによる非ギャンブル構造運用（Open-APEX） — 受託営業ゼロ・価格当てゼロの構造的エンジニア資産運用。物理遅延差（L1合意 730ms 対 東京Maker 1.7-3.5ms）、負手数料Makerリベート（純円 -2〜-6 bps・為替リスク 0.00%・05:45 JST ロールオーバー前遮断）、法定開示オープンデータ（金融庁 EDINET PDL 1.0 市場買付/ToSTNeT-3分離・東証 T+2 15:15 JST 郵送物ゼロ）、オンチェーン原子的Revert（Read-Precompile 0x0806 / 0x0807 / 0x0808）、L4透明マント（平時稼働 93.8%・重症逆選択マークアウト 1.62x 圧縮）を組み合わせる。
- **EN**: Non-gambling, zero-client-sales structural asset engineering. Harvests observable latency physics (730ms L1 consensus vs 1.7-3.5ms Tokyo Maker), negative-fee Maker rebates (-2 to -6 bps pure-JPY, 0.00% FX risk, 05:45 JST pre-rollover flatten), statutory corporate disclosures (Japan FSA EDINET PDL 1.0 open-market buyback vs ToSTNeT-3 filter + TSE T+2 15:15 JST zero-postal-mail rule), on-chain atomic revert (Read-Precompile 0x0806 / 0x0807 / 0x0808), and L4 Sniper Cloak (93.8% calm uptime, 1.62x severe adverse markout reduction).
- **Best role**: Engineers applying distributed-systems rigor, deterministic safety valves, and open MCP telemetry.

### AXIS-4-DIRECTIONAL-GAMBLING-ANTIPATTERN — Excluded Anti-Patterns: Directional Prediction Bots, Naive Thin-Spread Takers & FX-Drift Illusion
- **JA**: 除外アンチパターン：価格予測Bot・薄サヤ海外Taker・為替ドリフト錯覚 — 本書が明確に除外する領域：方向感やLLM予測に頼るデイトレBot、730ms往復遅延下で片足40.0%を取り逃がす薄サヤ海外Taker、およびドル円変動を売買収益と誤認する未ヘッジ為替ドリフト。
- **EN**: Explicitly excluded from this textbook: discretionary/LLM price-prediction day-trading bots, naive thin-spread overseas taker arb (40.0% single-leg miss rate under 730ms Tokyo->L1 RTT), and unhedged FX-drift illusion that masks negative trading alpha behind USD/JPY moves.
- **Best role**: Study solely as failure-mode autopsy cases before deploying real capital.

## 2. Curated Open-Source & Statutory Data Catalog

| ID | Category | Tool / Dataset | MCP Ready | Quickstart |
| --- | --- | --- | --- | --- |
| `LEDGER-GHOSTFOLIO` | `portfolio_ledger` | **Ghostfolio (Self-Hosted Wealth Tracker)** — Open-source, privacy-first wealth management dashboard for multi-asset holdings, allocation drift, and net-worth reporting. | `false` | `docker compose up -d # see official ghostfolio repo` |
| `LEDGER-BEANCOUNT` | `portfolio_ledger` | **Beancount / Plain-Text Double-Entry Accounting** — Git-versioned plain-text double-entry ledger ensuring exact cost-basis tracking, multi-currency reconciliation, and auditable tax exports. | `false` | `pip install beancount fava` |
| `MCP-OPEN-APEX-ORACLE` | `market_neutral_mcp` | **Open-APEX Headless Oracle (apex-hl-oracle, 21 MCP Tools)** — Zero-dependency Python SDK and Streamable HTTP Remote MCP server exposing L4 toxicity telemetry, Tokyo Pure-JPY cross weather, GAIA 9-domain matrices, and 0 USDC VIP access. | `true` | `pip install apex-hl-oracle` |
| `MCP-READ-PRECOMPILE-ATOMIC` | `market_neutral_mcp` | **Hyperliquid Read-Precompile Atomic Revert Pattern (0x0806 / 0x0807 / 0x0808)** — On-chain atomic check-and-revert specification for HyperEVM contracts reading live L1 oracle/spot/BBO states without stale off-chain relays. | `true` | `curl -s -A "apex-hl-oracle/1.2" https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/open-blueprint` |
| `DATA-EDINET-PDL1` | `statutory_open_data` | **Japan FSA EDINET PDL 1.0 Buyback & ToSTNeT-3 Filter** — Statutory corporate disclosure open data (PDL 1.0) separating true open-market share buybacks from off-auction ToSTNeT-3 blocks, paired with TSE T+2 15:15 JST zero-postal-mail calendar hygiene. | `true` | `curl -s -A "apex-hl-oracle/1.2" https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/filings-macro-radar` |
| `DATA-GAIA-9DOMAIN-2853` | `statutory_open_data` | **GAIA 9-Domain Open Benchmark (2,853 Pairs w/ Null Results)** — Zero-cost, commercially clean exogenous benchmark combining NOAA GFS, USGS, Steam, openFDA, US Federal Register, AI Model Velocity, Cloud Outages, Polygon FX, and EDINET/SEC EDGAR across 318 perpetual assets. | `true` | `curl -s -A "apex-hl-oracle/1.2" https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/gaia-matrix` |
| `TEST-CHRONOS-730MS` | `reality_crash_testing` | **Chronos 730ms Consensus Latency Reality Simulator** — Pre-deployment execution sandbox replaying empirical Tokyo->L1 RTT distributions (619-993ms, p50=730ms, p90=940ms) to expose naive thin-spread taker decay before risking live capital. | `true` | `curl -s -A "apex-hl-oracle/1.2" https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/chronos-reality-sim` |
| `TEST-FORGE-1620` | `reality_crash_testing` | **Chronos Adversarial Forge (1,620-Run Mutation Suite)** — Automated adversarial fuzzing harness mutating L2 orderbook tapes across flash crashes, rollover spikes, and stale-WS windows to verify zero kill-switch latches and zero single-leg leaks. | `true` | `curl -s -A "apex-hl-oracle/1.2" https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/forge-crash-test` |
| `AUDIT-PNL-FX-DOCTOR` | `execution_safety_audit` | **Pure PnL & FX Illusion Doctor** — Separates USD/JPY FX revaluation drift from pure trading execution edge (`pure_trading_pnl_jpy = total_realized_pnl_jpy - fx_revaluation_pnl_jpy`) and audits sniper adverse markout exposure. | `true` | `curl -s -A "apex-hl-oracle/1.2" https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/pnl-fx-doctor` |
| `AUDIT-ERROR-DICTIONARY` | `execution_safety_audit` | **API Error-String Reverse-Lookup Monopoly Dictionary** — Bilingual deterministic fix encyclopedia for real-battle pitfalls: unifiedAccount zero perp margin, HIP-3 asset_id offsets, GMO ERR-5003 & 05:45 JST rollover, ToSTNeT-3, T+2, and Cloudflare 1010 User-Agent blocks. | `true` | `curl -s -A "apex-hl-oracle/1.2" https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/error-dictionary` |

## 3. Quickstart Verification (Cloudflare-Safe User-Agent)

```bash
pip install apex-hl-oracle
curl -s -A "apex-hl-oracle/1.2" https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/awesome-quant
python3 -c "import urllib.request,json; r=urllib.request.Request('https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/awesome-quant',headers={'User-Agent':'apex-hl-oracle/1.2'}); print(json.loads(urllib.request.urlopen(r,timeout=10).read())['matched_count'])"
```

## 4. Compliance & Neutrality

Strictly descriptive educational and market-structure reference software provided AS-IS under the MIT License (investment_advice: false, trading_signal: false, personalized_recommendation: false, profit_guarantee: false, dry_run_default: true).

Optional Hyperliquid referral disclosure (`APEXORACLE`): Optional official Hyperliquid referral link/code: grants new accounts a 4% protocol trading fee discount on first $25M volume while supporting free neutral oracle operations. Not investment advice.
