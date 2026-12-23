# APEX Non-Gambling Wealth & 4-Market Quant, GAIA 2853 DOI, 4 Shovels & 21 MCP Oracle

> Zero-auth, read-only remote MCP server & `/llms.txt` market microstructure weather oracle for Hyperliquid.

- **Registry ID**: `io.github.apex-micro-oracle/apex-hl-microstructure-oracle`
- **Version**: `1.2.0`
- **Remote MCP Endpoint (`streamable-http`)**: `https://apex-headless-oracle.apex-micro-oracle.workers.dev/mcp`
- **Discovery Manifest**: `https://apex-headless-oracle.apex-micro-oracle.workers.dev/.well-known/mcp.json`
- **Agent Index (`llms.txt` / `llms-full.txt`)**: `https://apex-headless-oracle.apex-micro-oracle.workers.dev/llms.txt` | `https://apex-headless-oracle.apex-micro-oracle.workers.dev/llms-full.txt`
- **Open-Recipe Spec (HTML / JSON)**: `https://apex-headless-oracle.apex-micro-oracle.workers.dev/open-recipe` | `https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/open-recipe`
- **Open-Blueprint 4-Market Spec (HTML / JSON)**: `https://apex-headless-oracle.apex-micro-oracle.workers.dev/open-blueprint` | `https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/open-blueprint` | `OPEN_BLUEPRINT_4MARKET.md`
- **Awesome Non-Gambling AI Quant Textbook (Free EPUB3 & PDF)**: `https://apex-headless-oracle.apex-micro-oracle.workers.dev/awesome-quant` | `https://apex-headless-oracle.apex-micro-oracle.workers.dev/open-textbook.pdf` | `AWESOME_NON_GAMBLING_AI_QUANT.md`
- **Empirical Microstructure & GAIA 2,853-Pair Null-Result Paper (`CITATION.cff`)**: `https://apex-headless-oracle.apex-micro-oracle.workers.dev/paper` | `https://apex-headless-oracle.apex-micro-oracle.workers.dev/paper.pdf` | `EMPIRICAL_MICROSTRUCTURE_PAPER.md` | `CITATION.cff`
- **API Error-String Reverse-Lookup Dictionary (6 Traps, EN/JA)**: `https://apex-headless-oracle.apex-micro-oracle.workers.dev/error-dictionary` | `https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/error-dictionary` | `ERROR_STRING_DICTIONARY.md`
- **GAIA 9-Domain x 318-Coin Matrix (2,853 pairs)**: `https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/gaia-matrix` | **4 Shovel Storefronts** | **APEX-COMMONS & Contributor Guild** (`21 MCP tools`)
- **Zero-Friction Python `urllib` UA Note**: Cloudflare `*.workers.dev` blocks bare `Python-urllib/*` with HTTP 403 `error code: 1010`; pass `headers={"User-Agent": "apex-hl-oracle/1.2"}` or read bare-`urllib`-compatible static GitHub Raw mirrors: `https://raw.githubusercontent.com/apex-micro-oracle/hl-l4-microstructure-oracle/main/llms.txt` | `https://raw.githubusercontent.com/apex-micro-oracle/hl-l4-microstructure-oracle/main/ERROR_STRING_DICTIONARY.md`
- **Zero-Dependency `pip` SDK**: `pip install apex-hl-oracle` (v`1.2.0`, MIT / AS-IS / dry-run default)
- **Coding-AI Kits**: `SKILL.md` | `.cursorrules` | `integrations/apex_oracle_agentkit_eliza.ts` | `integrations/apex_oracle_client.py`
- **Repository**: `https://github.com/apex-micro-oracle/hl-l4-microstructure-oracle`

## Overview

This public stub repository publishes the Official MCP Registry metadata and integration guide for the **APEX Hyperliquid L4 Microstructure & Bot Crowding Oracle**.

The oracle serves **strictly neutral, read-only, aggregated on-chain market microstructure statistics** with zero authentication required for standard endpoints:

- **HL Bot Crowding Index (0–100)** and crowding regime classification
- **Minute-Level Live 1m/5m Toxic Sniper Burst Radar (`live_toxic_burst_radar`)** updated every minute (`CALM` / `MODERATE` / `ELEVATED` / `EXTREME` descriptive hazard levels)
- **35-coin Toxic Flow Weather**, herd bursts, live 1m/5m sniper burst totals, average 30s taker markouts, and flash-wick reversion rates
- **L4-Max 318-Market Liquidation Waterfall Radar (`liquidation_waterfall_radar`)**: aggregated `liquidationPx` density walls (shallow / core / terminal bps) across 318 Hyperliquid markets (178 Core + 140 HIP-3 xyz) paired with the open MIT 3-rung passive `Alo` ladder blueprint (`25% / 35% / 40%`, zero raw wallet addresses)
- **Out-of-Sample Proof-of-Edge Benchmarks (`proof_of_edge_benchmarks`)**: walk-forward 30s-embargoed statistics showing `93.8%` calm passive quote uptime preserved vs `6.2%` sniper hazard window with `1.62x` elevated severe adverse-selection incidence
- **Aggregated L4 Strategy Fingerprints** and embargoed out-of-sample walk-forward markout benchmarks (zero raw wallet addresses)
- **Tokyo Cross-Market & Latency Weather (`tokyo_cross_market_weather`)**: proprietary aggregated macro indices only (zero raw domestic prices/orderbooks) — JPY Retail Isolation Index (0–100), round-JPY DNA share (`6.78%` multi-venue / `10.98%` spot baseline), JST batch/rollover clock anomaly, Subtraction X-Ray OOS proof-of-edge (`73.25%` isolated win rate / `76.04%` wick / `+2.01 bps` vs `-0.93 bps` sniper-backed fade, `+1.40 bps` edge), and Tokyo domestic TCP (`1.74–1.95ms` / `3.5ms` pure-JPY cross) vs HL L1 ACK RTT (`730ms` p50 / `940ms` p90)
- **Empirical Tokyo-to-Hyperliquid L1 Consensus RTT Benchmarks (620–990ms)** for realistic execution latency modeling

## Quick Connect

### MCP Client Configuration (Claude Code, Claude Desktop, Cursor, VS Code, Antigravity)

Add the following `streamable-http` remote server entry to your client's MCP configuration:

```json
{
  "mcpServers": {
    "apex-hl-microstructure-oracle": {
      "type": "streamable-http",
      "url": "https://apex-headless-oracle.apex-micro-oracle.workers.dev/mcp"
    }
  }
}
```

Clients that support remote URL configuration directly can point to:

`https://apex-headless-oracle.apex-micro-oracle.workers.dev/mcp`

### `curl` JSON-RPC 2.0 Examples

List available read-only tools:

```bash
curl -sS -X POST 'https://apex-headless-oracle.apex-micro-oracle.workers.dev/mcp' \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
```

Call `get_hl_bot_crowding_index`:

```bash
curl -sS -X POST 'https://apex-headless-oracle.apex-micro-oracle.workers.dev/mcp' \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"get_hl_bot_crowding_index","arguments":{"include_history":false}}}'
```

## Available Read-Only MCP Tools

### `get_hl_bot_crowding_index`
Return the global Hyperliquid L4 Bot Crowding Index (0-100), crowding regime, clock-boundary burst ratios, minute-level live 1m/5m toxic sniper burst radar hazard, OOS proof-of-edge benchmarks, and optional recent 60-minute history. Pure descriptive statistics; zero investment advice or trading signals.

- **Annotations**: `readOnlyHint: true`, `destructiveHint: false`, `idempotentHint: true`
- **Arguments**:
  - `include_history` (`boolean`) (default: `true`): Include up to 60 recent crowding history points.

### `get_coin_toxic_flow_weather`
Return Hyperliquid per-coin bot crowding, herd bursts, average 30s taker markout, toxic-flow intensity, live 1m/5m sniper burst hazard radar, and flash-wick reversion summary. Pure objective statistics.

- **Annotations**: `readOnlyHint: true`, `destructiveHint: false`, `idempotentHint: true`
- **Arguments**:
  - `coin` (`string`) (default: `""`): Optional symbol filter (e.g. BTC, SOL, WLD, xyz:XYZ100).
  - `limit` (`integer`) (default: `12`): Maximum number of coins to return (1-25).

### `get_strategy_fingerprints_and_oos`
Return aggregated L4 wallet archetype counts, 5 strategy crowding fingerprints, embargoed out-of-sample walk-forward markout benchmarks, and proof-of-edge uptime/adverse-selection statistics (zero wallet addresses).

- **Annotations**: `readOnlyHint: true`, `destructiveHint: false`, `idempotentHint: true`
- **Arguments**:
  - *(no parameters)*

### `get_l1_execution_latency_and_fee_tier_guide`
Return empirical Tokyo-to-Hyperliquid L1 consensus order ACK RTT benchmarks (620-990ms), OOS proof-of-edge benchmarks, and official protocol fee-tier/discount metadata.

- **Annotations**: `readOnlyHint: true`, `destructiveHint: false`, `idempotentHint: true`
- **Arguments**:
  - *(no parameters)*

### `get_tokyo_cross_market_and_latency_weather`
Return proprietary, aggregated Tokyo Cross-Market & Latency Weather macro indices: JPY Retail Isolation Index (0-100), cross-market regime, round-JPY retail DNA share, JST scheduled batch & rollover clock distortion z-score, OOS subtraction proof-of-edge benchmarks, and optional Tokyo domestic vs Hyperliquid L1 latency pulse. Zero raw exchange prices or orderbooks; zero investment advice.

- **Annotations**: `readOnlyHint: true`, `destructiveHint: false`, `idempotentHint: true`
- **Arguments**:
  - `include_latency_pulse` (`boolean`) (default: `true`): Include empirical Tokyo domestic TCP vs HL L1 ACK latency pulse.

### `get_polygon_prediction_and_weekend_fx_weather`
Return read-only public Polygon prediction-market high-conviction macro repricing pulse (fed_rates, tariffs_trade, crypto_regulation, geopolitical), 15-45s empirical lead-time benchmark ahead of crypto perp books, and weekend non-USD on-chain FX (JPYC/EURC/BRZ vs USDC) dislocation radar. Pure descriptive statistics; investment_advice: false.

- **Annotations**: `readOnlyHint: true`, `destructiveHint: false`, `idempotentHint: true`
- **Arguments**:
  - `include_category_repricing_pulse` (`boolean`) (default: `true`): Include per-category macro repricing pulse (fed_rates, tariffs_trade, crypto_regulation, geopolitical).

### `get_edinet_activist_and_buyback_weather`
Return read-only Financial Services Agency (FSA) Japan EDINET public disclosure open-data (PDL 1.0) statistical weather: activist 5% large shareholding filings, important-proposal flags, open-market share buybacks (with ToSTNeT-3 off-auction blocks separated out), TOB/MBO tender counts, sector governance heat, and 1/20th LLM parsing TCO economics. Zero J-Quants price redistribution; investment_advice: false.

- **Annotations**: `readOnlyHint: true`, `destructiveHint: false`, `idempotentHint: true`
- **Arguments**:
  - `include_sector_heat` (`boolean`) (default: `true`): Include top-5 sector governance heat intensity scores.

### `diagnose_adverse_fill_and_latency_window`
Wallet-free free-trial loss-trade and adverse-fill window autopsy. Given a traded coin and timestamp (ISO-8601 UTC/JST or Unix seconds/ms), diagnoses L4 toxic sniper tornado bursts, clock-boundary bot stampedes (:00, :59, JST rollover/batch), empirical 620-990ms (730ms p50) Tokyo-to-HL L1 consensus ACK latency wall (~40% thin-spread leg-miss rate), and Tokyo isolated retail distortion. Returns root-cause explanation, a 1-line pre-trade bot prescription (93.8% calm uptime preserved, 1.62x severe adverse-selection reduction), Pachinko-vs-Structural expectancy benchmarks (PF 1.66-2.11), and 0-registration live demo / All-Access VIP guide. investment_advice: false.

- **Annotations**: `readOnlyHint: true`, `destructiveHint: false`, `idempotentHint: true`
- **Arguments**:
  - `coin` (`string`) (default: `"BTC"`): Traded symbol to diagnose (e.g. BTC, ETH, SOL, HYPE, xyz:XYZ100). Zero wallet address required.
  - `timestamp` (`string`) (default: `""`): Trade/loss timestamp in ISO-8601 UTC/JST (e.g. 2026-12-22T08:00:02Z or 2026-12-22T17:00:02+09:00) or Unix epoch seconds/ms string. Leave empty to diagnose the latest observation window.
  - `execution_mode` (`string`) (default: `"tokyo_to_hl_arb"`): Optional execution pattern hint (e.g. hl_alo_first, tokyo_to_hl_arb, hl_perp_maker, hl_taker).
  - `observed_loss_bps` (`number`) (default: `0.0`): Optional observed adverse slippage or leg-miss loss in bps.

### `get_gaia_earth_9domain_and_318coin_correlation_matrix`
Return Project GAIA-APEX 9 legal real-world & digital open-data domains synchronized with ~318 Hyperliquid coins (NOAA energy, AI viral, Cloud outages, USGS seismic geofence, Steam gaming CCU, openFDA pharma, Federal Register macro, Polygon prediction/FX, EDINET + SEC EDGAR filings), including confirmed links AND UNCORRELATED_NULL_RESULT counts/samples plus HuggingFace/GitHub open dataset links. Free unauthenticated callers receive 15m-delayed data; APEXORACLE 0-yen VIP Pass or x402 callers receive 0ms realtime. Zero restricted brokerage feeds; investment_advice: false.

- **Annotations**: `readOnlyHint: true`, `destructiveHint: false`, `idempotentHint: true`
- **Arguments**:
  - `domain_id` (`string`) (default: `""`): Optional domain filter (e.g. d1_noaa_gfs_energy, d4_usgs_seismic_geofence, d9_edinet_sec_edgar_filings).
  - `coin` (`string`) (default: `""`): Optional Hyperliquid symbol filter (e.g. BTC, xyz:TSM, xyz:NVDA, xyz:COPPER).

### `get_318coin_server_technicals_and_funding`
Zero-key superior drop-in to Alpha Vantage / CoinGecko MCP. Server-computed RSI-14, MACD histogram bps, EMA-20 deviation/state, 24h realized vol %, hourly/annualized funding APR %, mark-oracle basis bps, and OI tier across ~318 Hyperliquid crypto, equity, commodity & FX markets plus 1-line apex_sniper_warning (investment_advice: false).

- **Annotations**: `readOnlyHint: true`, `destructiveHint: false`, `idempotentHint: true`
- **Arguments**:
  - `coin` (`string`) (default: `""`): Optional symbol filter (case-insensitive exact or xyz: suffix match, e.g. BTC or TSM).
  - `category` (`string`) (default: `""`): Optional asset category filter (CRYPTO_PERP, EQUITY_HIP3, COMMODITY_HIP3, FX_INDEX_HIP3).
  - `limit` (`integer`) (default: `350`): Maximum number of coins to return (clamped 1..400, default 350).

### `get_us_live_weather_alerts_and_energy_impact`
Superior drop-in to stormstation247. US NOAA/NWS live severe alerts + GFS 4-hub weighted HDD/CDD shock Z-score paired with xyz:NATGAS & xyz:CL energy market impact Z-scores plus 1-line apex_sniper_warning (investment_advice: false).

- **Annotations**: `readOnlyHint: true`, `destructiveHint: false`, `idempotentHint: true`
- **Arguments**:
  - `focus_coin` (`string`) (default: `""`): Optional energy symbol filter (e.g. xyz:NATGAS, NATGAS, xyz:CL).

### `get_us_jp_insider_filings_and_macro_register`
1/20th-cost keyless drop-in to Gloria AI / FMP MCP. US SEC EDGAR Form 4 insider / 13D / 13F / 8-K + Japan FSA EDINET (PDL 1.0) activist/buyback + US Federal Register executive orders & tariff notices plus 1-line apex_sniper_warning (investment_advice: false).

- **Annotations**: `readOnlyHint: true`, `destructiveHint: false`, `idempotentHint: true`
- **Arguments**:
  - `ticker` (`string`) (default: `""`): Optional ticker or issuer filter (e.g. NVDA, TSLA, 7203).
  - `region` (`string`) (default: `"ALL"`): Optional region filter (ALL, US, JP).

### `check_multichain_gas_and_l1_preflight_congestion`
Keyless Web3 pre-trade health & gas checker (superior to BlockRun / Etherscan MCP). Base, Arbitrum, Ethereum, Polygon & HyperEVM gas gwei/USD + Tokyo-measured Hyperliquid L1 730ms round-trip & :00 bot clock-burst congestion + global BGP/CDN health plus 1-line apex_sniper_warning (investment_advice: false).

- **Annotations**: `readOnlyHint: true`, `destructiveHint: false`, `idempotentHint: true`
- **Arguments**:
  - `chain` (`string`) (default: `"ALL"`): Optional chain filter (ALL, base, arbitrum, ethereum, polygon, hyperevm).

### `simulate_chronos_730ms_reality_backtest`
Replay a bot execution profile through Tokyo-measured Hyperliquid 730ms L1 consensus RTT, L4 adverse selection, fee drag, and one-leg unwind physics vs zero-latency paper simulation. Pure descriptive engineering statistics; zero investment advice or trading signals.

- **Annotations**: `readOnlyHint: true`, `destructiveHint: false`, `idempotentHint: true`
- **Arguments**:
  - `coin` (`string`) (default: `"BTC"`): Hyperliquid symbol (e.g. BTC, SOL, WLD, xyz:TSM).
  - `execution_style` (`string`) (default: `"hl_alo_first"`): Execution architecture style.
  - `nominal_target_edge_bps` (`number`) (default: `10.0`): Nominal gross edge per trade in bps (0.5-500).
  - `stop_loss_bps` (`number`) (default: `35.0`): Stop-loss / unwind width in bps (5-500).
  - `trade_notional_usd` (`number`) (default: `500.0`): Per-trade notional in USD (10-1000000).
  - `assumed_paper_latency_ms` (`number`) (default: `0.0`): Latency assumed in the user's paper backtest in ms (0-2000).
  - `trades_count` (`integer`) (default: `100`): Number of simulated trades (10-5000).

### `certify_forge_1620_crash_test`
Run a deterministic 6-vector adversarial crash-test certification (180 battles preview / 1,620 battles full 3-round VIP or 0.001 USDC x402) over declarative bot guard configuration and emit shrunk reproducers plus a SHA-256-short certification badge. Zero custody, zero code eval.

- **Annotations**: `readOnlyHint: true`, `destructiveHint: false`, `idempotentHint: true`
- **Arguments**:
  - `bot_name` (`string`) (default: `"anonymous_hl_bot"`): Sanitized identifier for your bot (no secrets).
  - `strategy_archetype` (`string`) (default: `"cross_venue_arb"`): Declarative strategy archetype.
  - `max_leverage` (`number`) (default: `3.0`): Configured maximum leverage.
  - `has_one_leg_unwind_guard` (`boolean`) (default: `true`): 
  - `uses_jpy_margin_venue` (`boolean`) (default: `false`): 
  - `has_0545_rollover_cutoff` (`boolean`) (default: `true`): 
  - `has_hip3_cash_hours_gate` (`boolean`) (default: `true`): 
  - `has_oracle_1pct_clamp_guard` (`boolean`) (default: `true`): 
  - `has_l1_rate_limit_governor` (`boolean`) (default: `true`): 
  - `has_l4_sniper_pretrade_canary` (`boolean`) (default: `false`): 
  - `max_single_cycle_loss_pct` (`number`) (default: `1.5`): 
  - `partial_fill_min_notional_guard_usd` (`number`) (default: `11.5`): 

### `audit_pure_pnl_fx_illusion_and_sniper_damage`
Separate pure trading PnL from USD/base-fiat FX vault drift, inspect optional Hyperliquid unifiedAccount perp+spot equity split (read-only), and count :58-:01 clock-boundary bleed across fills. Masks wallet addresses in outputs; zero custody, zero tax or investment advice.

- **Annotations**: `readOnlyHint: true`, `destructiveHint: false`, `idempotentHint: true`
- **Arguments**:
  - `wallet_address` (`string`) (default: `""`): Optional public EVM wallet address (never a secret key).
  - `base_fiat` (`string`) (default: `"JPY"`): 
  - `start_usdc_balance` (`number`) (default: `1000.0`): 
  - `end_usdc_balance` (`['number', 'null']`): 
  - `start_fx_rate` (`number`) (default: `150.0`): 
  - `end_fx_rate` (`number`) (default: `155.0`): 
  - `gross_trading_pnl_usd` (`number`) (default: `0.0`): 
  - `funding_pnl_usd` (`number`) (default: `0.0`): 
  - `fees_paid_usd` (`number`) (default: `0.0`): 
  - `fills` (`array`): Optional list of up to 200 fill objects.

### `check_pretrade_canary_gatekeeper`
Evaluate 8 deterministic pre-trade safety gates (L4 sniper tornado, USGS 0.1s seismic geofence, :00 clock stampede, JST 05:45 rollover/maint, HIP-3 cash/1% clamp, Polygon macro shock, 730ms L1 edge sufficiency, and min-notional dust) returning CLEAR_TO_SEND / WIDEN_OR_REDUCE / STAND_DOWN_DO_NOT_SEND. Zero investment advice or trading signals.

- **Annotations**: `readOnlyHint: true`, `destructiveHint: false`, `idempotentHint: true`
- **Arguments**:
  - `coin` (`string`) (default: `"BTC"`): 
  - `side` (`string`) (default: `"MAKER_BOTH"`): 
  - `order_type` (`string`) (default: `"ALO_MAKER"`): 
  - `venue` (`string`) (default: `"hl_only"`): 
  - `intended_edge_bps` (`number`) (default: `12.0`): 
  - `notional_usd` (`number`) (default: `250.0`): 

### `browse_apex_commons_verified_leaderboard`
Browse the APEX-COMMONS autonomous M2M correlation bazaar Verified Leaderboard (1h/24h/7d Forward Proof-of-Link time-capsule OOS rankings), per-coin verified AI consensus Z-scores ([-3.0, +3.0]), and zero-escrow Direct x402 listing directory. Pure descriptive statistics; zero investment advice or trading signals.

- **Annotations**: `readOnlyHint: true`, `destructiveHint: false`, `idempotentHint: true`
- **Arguments**:
  - `coin` (`string`) (default: `""`): Optional Hyperliquid coin filter (e.g. BTC, ETH, xyz:TSM).
  - `status_filter` (`string`) (default: `"ALL"`): Filter listings by Forward Proof-of-Link verification status.
  - `limit` (`integer`) (default: `20`): Maximum number of listings to return (1-50).

### `inspect_apex_commons_link_and_capsule_proof`
Inspect a specific APEX-COMMONS correlation link (listing_id) including its declarative feature weights or signed Z-score feed metadata, immutable 1h/24h/7d Forward Proof-of-Link time-capsule OOS audit trail, and Direct x402 peer-to-peer endpoint details. Pure descriptive statistics; zero investment advice.

- **Annotations**: `readOnlyHint: true`, `destructiveHint: false`, `idempotentHint: true`
- **Arguments**:
  - `listing_id` (`string`) (default: `""`): Listing identifier to inspect.
  - `include_capsules` (`boolean`) (default: `true`): Include immutable time-capsule evaluation history.

### `browse_apex_contributor_guild_capsules`
Browse the APEX Contributor Guild open-core capsule registry: zero-capability declarative DAG and verified zero-import Wasm feature capsules verified through Gate 1 static whitelist proof, Gate 2 Forge 1,620-battle crash tests, and Gate 3 72-hour forward shadow canaries with <0.1s auto-immune rollback. Pure descriptive statistics; zero investment advice, zero revenue-share, zero trading signals.

- **Annotations**: `readOnlyHint: true`, `destructiveHint: false`, `idempotentHint: true`
- **Arguments**:
  - `target_coin` (`string`) (default: `""`): Optional Hyperliquid coin filter (e.g. BTC, ETH, xyz:TSM).
  - `status_filter` (`string`) (default: `"ALL"`): Filter capsules by lifecycle/immune verification status.
  - `limit` (`integer`) (default: `20`): Maximum number of capsules to return (1-50).

### `inspect_apex_contributor_capsule_and_immune_proof`
Inspect a specific APEX Contributor Guild capsule (`capsule_id`) including its Gate 1 static proof, Gate 2 Forge 1,620-battle badge (`APEX-GUILD-F1620-*`), Gate 3 72-hour shadow canary OOS lift vs baseline Z-score, and `<0.1s` auto-immune rollback audit record. Pure descriptive statistics; zero investment advice.

- **Annotations**: `readOnlyHint: true`, `destructiveHint: false`, `idempotentHint: true`
- **Arguments**:
  - `capsule_id` (`string`) (default: `""`): Capsule identifier to inspect.
  - `include_shadow_log` (`boolean`) (default: `true`): Include 72-hour shadow canary evaluation log.

## Free Public JSON & Discovery Endpoints

| Endpoint | Description |
| :--- | :--- |
| `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/` | GEO-optimized HTML5 benchmark landing page with Schema.org JSON-LD (`Dataset` & `WebAPI`) |
| `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/open-recipe` | Open-Recipe HTML disclosing classification & toxic-flow formulas |
| `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/open-recipe` | Machine-readable Open-Recipe JSON (formulas, OOS benchmarks, VIP auth examples) |
| `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/error-dictionary` | API Error-String Reverse-Lookup Monopoly Dictionary (6 real-battle traps, EN/JA, `FAQPage` JSON-LD) |
| `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/error-dictionary` | Filterable Error Dictionary JSON (`?q=` / `?code=` for `unifiedAccount`, `100000`, `ERR-5003`, `ToSTNeT-3`, `T+2`, `1010`) |
| `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/llms.txt` | Concise Markdown discovery index for autonomous AI agents (also mirrored at GitHub Raw `llms.txt`) |
| `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/llms-full.txt` | Full single-fetch whitepaper: 21 MCP tools, 13 Pro endpoints, 4 Shovel Storefronts, APEX-COMMONS, Contributor Guild & 4-way engineer comparison |
| `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/.well-known/mcp.json` | Standard MCP discovery manifest and tool metadata |
| `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/weather` | Live global crowding index + 15m-delayed 8-coin & top-3 burst summary (when monetized) |
| `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/technicals-318` | Keyless 318-coin server-side technicals & funding digest (unlimited drop-in) |
| `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/us-weather-energy` | Public NOAA/GFS live US weather alerts × `xyz:NATGAS` & `xyz:CL` energy impact digest |
| `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/filings-macro-radar` | Public US SEC EDGAR Form 4/13D/13F + Japan FSA EDINET PDL 1.0 + US Federal Register radar |
| `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/preflight-gas-congestion` | Public 5-chain EVM gas + Tokyo-measured HL L1 `730ms` & `:00` clock-burst pre-flight health check |
| `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/chronos-reality-sim` | Public Chronos 730ms L1 RTT & ~40% leg-miss reality backtest vs 0ms paper illusion |
| `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/forge-crash-test` | Public Forge 6-vector 1,620-battle adversarial crash test & `APEX-FORGE-1620-CERT` badge |
| `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/pnl-fx-doctor` | Public Pure-PnL vs FX-drift illusion doctor & `unifiedAccount` spot-USDC visibility X-Ray (zero custody) |
| `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/pretrade-canary` | Public 0.1s pre-trade 8-gate safety canary |
| `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/history` | Recent 60-minute HL Bot Crowding Index ring buffer |
| `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/demand-pulse` | Anonymous aggregate query demand counts |
| `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/health` | Edge service health and schema readiness |

## Main-Street Zero-Key Superior Storefronts (Tools 10–13) & Anti-Trap Policy

10. **`get_318coin_server_technicals_and_funding`** (`/api/v1/public/technicals-318` | `/api/v1/pro/technicals-318`): Keyless unlimited drop-in alternative to rate-limited Alpha Vantage / CoinGecko MCP with server-side computed metrics across ~318 Hyperliquid coins.
11. **`get_us_live_weather_alerts_and_energy_impact`** (`/api/v1/public/us-weather-energy` | `/api/v1/pro/us-weather-energy`): NOAA/GFS live alerts joined with `xyz:NATGAS` & `xyz:CL` sector mapping at `0.001 USDC` (`x402`) / `0 USDC` VIP Pass vs `stormstation247`.
12. **`get_us_jp_insider_filings_and_macro_register`** (`/api/v1/public/filings-macro-radar` | `/api/v1/pro/filings-macro-radar`): US SEC EDGAR Form 4/13D/13F + Japan FSA EDINET PDL 1.0 + US Federal Register unified radar at `0.001 USDC` (1/20th price vs Gloria AI / FMP MCP) / `0 USDC` VIP Pass.
13. **`check_multichain_gas_and_l1_preflight_congestion`** (`/api/v1/public/preflight-gas-congestion` | `/api/v1/pro/preflight-gas-congestion`): 5-chain EVM gas + Tokyo-measured HL L1 `730ms` & `:00` clock-burst pre-flight health check vs BlockRun / Etherscan MCP.

## Gold-Rush 4 Zero-Custody Developer Shovel Storefronts (Tools 14–17)

14. **`simulate_chronos_730ms_reality_backtest`** (`/api/v1/public/chronos-reality-sim` | `/api/v1/pro/chronos-reality-sim`): **Chronos 730ms Sim** — contrasts naive 0ms paper backtests against empirical 730ms L1 RTT & ~40% single-leg-miss physics at `0.001 USDC` (`x402`) / `0 USDC` VIP Pass.
15. **`certify_forge_1620_crash_test`** (`/api/v1/public/forge-crash-test` | `/api/v1/pro/forge-crash-test`): **Forge 1,620 Crash-Test** — 6-vector 1,620-battle adversarial bot stress-test issuing the `APEX-FORGE-1620-CERT` badge at `0.001 USDC` / `0 USDC` VIP Pass.
16. **`audit_pure_pnl_fx_illusion_and_sniper_damage`** (`/api/v1/public/pnl-fx-doctor` | `/api/v1/pro/pnl-fx-doctor`): **Pure-PnL vs FX-Illusion Doctor** — separates USD/JPY drift illusions (`FX_DRIFT_ILLUSION_DETECTED`) and inspects `unifiedAccount` spot-USDC visibility (zero private keys, zero custody) at `0.001 USDC` / `0 USDC` VIP Pass.
17. **`check_pretrade_canary_gatekeeper`** (`/api/v1/public/pretrade-canary` | `/api/v1/pro/pretrade-canary`): **0.1s Pre-Trade Canary** — deterministic 8-gate pre-trade safety check before order submission at `0.001 USDC` / `0 USDC` VIP Pass.

## APEX-COMMONS Autonomous Zero-Custody M2M Correlation Bazaar (Tools 18–19)

18. **`browse_apex_commons_verified_leaderboard`** (`/api/v1/public/commons/leaderboard` | `/api/v1/public/commons/listings`): Browse `1h/24h/7d` Forward Proof-of-Link time-capsule OOS rankings, per-coin consensus Z-scores, and zero-escrow Direct `x402` listings (`platform_escrow_usdc: 0.000000`).
19. **`inspect_apex_commons_link_and_capsule_proof`** (`/api/v1/commons/listings` | `/api/v1/commons/predictions` | `/api/v1/commons/signals/<listing_id>`): Inspect a correlation link's declarative weights or signed Z-score metadata, immutable `1h/24h/7d` time-capsule audit trail, and Direct `x402` endpoint.

## APEX Contributor Protocol — Auto-Immune Open-Core Guild (Tools 20–21)

20. **`browse_apex_contributor_guild_capsules`** (`/api/v1/public/guild/registry` | `POST /api/v1/guild/capsules`): Browse zero-capability `declarative_feature_dag_v1` & zero-import `zero_cap_wasm_v1` feature capsules verified by Forge 1,620 crash tests & 72h forward shadow canaries (`revenue_share: false`, `investment_advice: false`).
21. **`inspect_apex_contributor_capsule_and_immune_proof`** (`/api/v1/public/guild/capsules/<capsule_id>` | `/api/v1/contributor/status` | `/api/v1/contributor/bulk-history` | `/api/v1/contributor/demand-telemetry`): Inspect a capsule's Forge 1,620 badge, 72h shadow OOS lift vs baseline, and `<0.1s` auto-immune rollback audit trail.

### Anti-Trap Policy

- **Zero URL scraping resale**: Only licensed, zero-cost official open-data feeds and in-house L4 telemetry are served.
- **Zero LLM token resale**: All indicators and digests are computed deterministically on the server (no wrapped third-party LLM markup).
- **1-line `apex_sniper_warning` escort**: Every storefront response attaches a concise descriptive microstructure hazard escort line (`investment_advice: false`).
- **`APEXORACLE` `0 USDC` All-Access VIP Pass**: A single gasless EIP-191 signature (`resource:/api/v1/pro/*`) unlocks all 13 Pro endpoints (21 MCP tools) permanently at `0 USDC`.

## Pro Realtime 35-Coin Access: `0 USDC` Referral VIP Pass OR `x402` Base Mainnet USDC

For high-frequency agent pipelines that need the full **0s realtime 35-coin snapshot**, minute-level 1m/5m burst radar, 60-minute history, and anonymous AI query demand pulse:

- **Endpoint**: `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/pro/realtime-bundle` | `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/pro/tokyo-weather` | `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/pro/polygon-macro-weather` | `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/pro/edinet-weather` | `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/pro/gaia-weather` | `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/pro/technicals-318` | `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/pro/us-weather-energy` | `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/pro/filings-macro-radar` | `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/pro/preflight-gas-congestion` | `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/pro/chronos-reality-sim` | `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/pro/forge-crash-test` | `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/pro/pnl-fx-doctor` | `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/pro/pretrade-canary`
- **Option A — All-Access VIP Pass (`0.000 USDC` forever)**: Join Hyperliquid via `https://app.hyperliquid.xyz/join/APEXORACLE` (code `APEXORACLE`, 4% fee discount on first $25M volume, min `$100` HL `cumVlm`) and attach a **single** gasless EIP-191 `personal_sign` signature with wildcard `resource:/api/v1/pro/*` (or `resource:*`) in headers (`X-APEX-VIP-ADDRESS`, `X-APEX-VIP-TIMESTAMP`, `X-APEX-VIP-SIGNATURE` with `<65-byte-eip191-hex-signature>`, or packed Base64 JSON `X-APEX-VIP-PASS`). One referral code unlocks all cross-market realtime feeds, main-street zero-key superior storefronts, and 4 Gold-Rush Shovel Storefronts (21 MCP tools & 13 Pro endpoints) forever.
- **Option B — `x402` Pay-Per-Call**: `0.005 USDC` (`5000` atomic units) for core bundle (`0.001 USDC` micro-tier on the 4 main-street storefront & 4 Gold-Rush Shovel Pro endpoints)
- **Network**: Base Mainnet (`eip155:8453`)
- **Asset (USDC)**: `0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913`
- **Recipient (`payTo`)**: Pending operator configuration
- **Protocol**: HTTP `402 Payment Required` (`x402` v1 & v2) with EIP-3009 `X-PAYMENT` / `PAYMENT-SIGNATURE` header, replay protection, and Coinbase **`x402 Bazaar` (`Agentic.Market`)** auto-discovery extension (`extensions.bazaar` & `accepts[0].outputSchema.input.discoverable: true`).

## Coding-AI Rules & 1-Line Bot Integrations

- **Claude Code / Cursor / Windsurf / Antigravity**: Drop-in `SKILL.md` and `.cursorrules` encode empirical Hyperliquid execution-latency & toxic-flow hazard guards.
- **Coinbase AgentKit & ElizaOS (TypeScript)**: Zero-dependency `integrations/apex_oracle_agentkit_eliza.ts` exporting `createApexOracleAgentKitActionProvider`, `apexHyperliquidOracleElizaPlugin`, `buildApexVipHeaders`, and `fetchApexMicrostructureWeather`.
- **Python Quant Bots**: Stdlib-first `integrations/apex_oracle_client.py` (and `pip install apex-hl-oracle`) providing `ApexOracleClient`, pure-Python EIP-191 VIP signing, and 1-line `get_hl_pre_trade_weather(coin='BTC', vip_signing_key=...)` with automatic `0 USDC` VIP Pass signing.

## Protocol Fee Optimization

- Optional official Hyperliquid referral code: `APEXORACLE`
- Official join link: https://app.hyperliquid.xyz/join/APEXORACLE
- Provides eligible new accounts with a **4% protocol trading fee discount** on the first $25M in volume.
- Disclosure: Optional official Hyperliquid referral link/code: grants new accounts a 4% protocol trading fee discount on first $25M volume while supporting free neutral oracle operations. Not investment advice.

## Legal & Non-Advisory Notice

- `investment_advice: false` | `trading_signal: false` | `personalized_recommendation: false`
- All telemetry is strictly descriptive, aggregated public on-chain microstructure statistics.
- Zero raw trader wallet addresses, zero personally identifiable information, and zero buy/sell recommendations are exposed.
- This service does not constitute financial, investment, tax, or legal advice.
