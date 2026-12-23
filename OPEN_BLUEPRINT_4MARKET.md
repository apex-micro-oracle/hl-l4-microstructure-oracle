# Open-APEX 4-Market Structural Quant Open-Blueprint (MIT / AS-IS / Dry-Run Default)

> Open-Blueprint x Live-Brain: 100% open MIT strategy math, 1-line live pre-trade weather nerve.
> Notice: strictly descriptive market-structure software provided AS-IS under MIT License (investment_advice: false, profit_guarantee: false).

## Quick Install (Zero Required Dependencies, Pure Python 3.9+ Stdlib)

```bash
pip install apex-hl-oracle
apex-hl-oracle blueprint
apex-hl-oracle demo-dry-run
```

## Canonical Endpoints

- **Open-Blueprint HTML**: `https://apex-headless-oracle.apex-micro-oracle.workers.dev/open-blueprint`
- **Open-Blueprint JSON**: `https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/open-blueprint`
- **Open-Recipe JSON**: `https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/open-recipe`
- **API Error-String Reverse-Lookup Dictionary (6 Traps, EN/JA)**: `https://apex-headless-oracle.apex-micro-oracle.workers.dev/error-dictionary` | `https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/error-dictionary`
- **Awesome Non-Gambling AI Quant Textbook (Free EPUB3/PDF)**: `https://apex-headless-oracle.apex-micro-oracle.workers.dev/awesome-quant` | `https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/awesome-quant` | `https://apex-headless-oracle.apex-micro-oracle.workers.dev/open-textbook.pdf`
- **Empirical Microstructure & GAIA 9-Domain 2,853-Pair Paper (`CITATION.cff`)**: `https://apex-headless-oracle.apex-micro-oracle.workers.dev/paper` | `https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/paper` | `https://apex-headless-oracle.apex-micro-oracle.workers.dev/paper.pdf`
- **Zero-Friction Python `urllib` UA Note**: Pass `headers={"User-Agent": "apex-hl-oracle/1.2"}` to avoid Cloudflare `*.workers.dev` `error code: 1010`, or read bare-`urllib`-compatible GitHub Raw mirror `https://raw.githubusercontent.com/apex-micro-oracle/hl-l4-microstructure-oracle/main/llms.txt` (`ERROR_STRING_DICTIONARY.md`).
- **GAIA 9-Domain Open Matrix (JSON)**: `https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/gaia-matrix` (includes `UNCORRELATED_NULL_RESULT` rows)
- **GAIA 9-Domain Live Weather (0ms VIP / x402)**: `https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/pro/gaia-weather`
- **Remote MCP (`streamable-http`)**: `https://apex-headless-oracle.apex-micro-oracle.workers.dev/mcp`
- **Agent Index (`llms.txt` / `llms-full.txt`)**: `https://apex-headless-oracle.apex-micro-oracle.workers.dev/llms.txt` | `https://apex-headless-oracle.apex-micro-oracle.workers.dev/llms-full.txt`

## 43-Battle Live Post-Mortem (Why Naive Bots Bleed)

- **Initial Record**: `4W-39L` across `43` cycles
- **Latency Wall**: `The 730ms (619-993ms) Hyperliquid L1 consensus RTT wall causes ~40% single-leg misses and severe adverse selection on naive thin-edge taker and HL_ALO_FIRST bots during L4 Sniper bursts.`
- **FX Drift Illusion Formula**: `pure_trading_pnl_jpy = total_realized_pnl_jpy - fx_revaluation_pnl_jpy` (Gate: `pure_trading_pnl_jpy > 0 and PF >= 1.3`)
- **Outcome**: Unseparated USD/JPY appreciation masks negative trading expectancy. Separating FX revaluation immediately exposed losing modes (S1 Mode 1 directional semi pair, multi-leg net-cancelling triangular carry, thin commodity carry, naive taker), which were culled immediately, raising live pure-trading gate PF to 1.66 - 2.11.

## 6 Open-Blueprint Strategies Across 4 Markets

### 1. S1-Gaia Mode 2: Smart-Tilt Equity Dispersion Seesaw (65:35), USGS 0.1s Seismic Shield & Off-Hours Time-Machine (`s1_equity_dispersion_basket`)
- **Market Pillar**: Market 1: HIP-3 Synthetic Equities x GAIA 9-Domain Earth Sensors
- **SDK Class**: `S1DispersionBlueprintBot` (alias: `S1GaiaSmartSeesawBlueprintBot`)
- **Structural Mechanism**: Maintains a crash-insured beta-hedged seesaw (50:50 baseline, Mode 1 isolated/disabled) and upgrades three live capabilities directly wired to APEXORACLE GAIA Weather Station: (1) Smart-Tilt Seesaw (50:50 -> 65:35) ONLY when an OOS-proven GAIA 9-domain shock (|Z| >= 2.0) aligns with L4 sector specialist SNIPER_TAKER_PRO wallet flow (retaining >=35% opposing crash insurance), (2) USGS 0.1s Industrial Geofence Seismic Brake & Distant Panic Fade across 10 Taiwan/Japan semiconductor fabs and Chile/Peru copper mines (protecting LONG legs in <0.1s before news headlines on direct hits while fading M6+ zero-damage distant headline panic when Snipers are calm), and (3) Weekend/Overnight Time-Machine Arbitrage capturing NOAA cold-wave, Steam CCU, and Polygon macro shocks while CME/NYSE/TSE cash venues are closed. Open-Blueprint x Live-Brain separation: static seesaw code without live APEXORACLE 9-domain + L4 specialist sniper telemetry fails against real informed flow.
- **Core Formula**: `seesaw_weights = (0.65, 0.35) if (oos_proven and abs(gaia_z) >= 2.0 and sign(gaia_z * oos_sign) == sign(sector_sniper_bias)) else (0.50, 0.50); usgs_long_brake = (geofence_hazard >= 55.0)`
- **Live-Brain Oracle Hook**: `get_hl_pre_trade_weather + get_polygon_macro_weather + get_gaia_earth_9domain_and_318coin_correlation_matrix`
- **Key Guardrails**:
  - 65:35 crash-insured smart tilt only on OOS-proven GAIA |Z| >= 2.0 + aligned specialist sniper flow; Mode 1 directional pair isolated/disabled
  - <0.1s USGS 10-site geofence LONG brake (hazard >= 55) on direct hits vs zero-damage M6+ distant headline panic fade when Snipers are calm
  - Off-hours HIP-3 oracle +/-1% clamp guard (veto >= 0.85%) and fail-closed Live-Brain veto when Weather Station API is unreachable

### 2. Sigma (Σ) HyperEVM Read-Precompile Atomic Arbitrage (`sigma_hyperevm_precompile_atomic`)
- **Market Pillar**: Market 1/2: HyperEVM x HyperCore
- **SDK Class**: `SigmaPrecompileBlueprintBot`
- **Structural Mechanism**: Exploits 2.0s discrete HyperEVM AMM blocks against 80ms HyperCore CLOB state via Read Precompiles 0x000...0806 (BBO), 0x000...0807 (Oracle), and 0x000...0808 (Spot) with on-chain auto-revert (~$0.006 gas, zero bad fills) and CoreWriter 0x3333...3333 Spot 2.0x fee-tier volume.
- **Core Formula**: `P_core_precompile - P_amm_exec > C_gas + C_hedge_fee + Pi_min`
- **Live-Brain Oracle Hook**: `get_hl_pre_trade_weather + get_polygon_macro_weather`
- **Key Guardrails**:
  - Atomic on-chain auto-revert guarantees zero partial/bad fills when inequality fails
  - Precompile addresses constructed dynamically at runtime from precompile ID
  - CoreWriter 0x3333...3333 routes eligible Spot legs for 2.0x fee-tier volume credit

### 3. Lambda (Λ) Pure-JPY Negative-Fee Maker Harvester (`lambda_domestic_neg_fee_harvester`)
- **Market Pillar**: Market 3: Tokyo Domestic Pure-JPY
- **SDK Class**: `LambdaNegativeFeeBlueprintBot`
- **Structural Mechanism**: Single-venue Tokyo pure-JPY passive Post-Only spot maker capturing -2 to -6 bps rebates paired with a 0.00% margin hedge, delivering 0.00% FX exposure.
- **Core Formula**: `net_rebate_bps = abs(maker_rebate_bps) - hedge_fee_bps - slippage_bps`
- **Live-Brain Oracle Hook**: `get_tokyo_cross_market_weather`
- **Key Guardrails**:
  - Minimum 1.8 tick coarse-tick cushion before posting passive quotes
  - Mandatory 05:45 JST pre-rollover flatten avoiding 06:00 JST 0.04% daily swap
  - 0.00% USD/JPY exposure (pure-JPY balance sheet)

### 4. Tokyo Pure-JPY Cross Subtraction X-Ray Reversion (`tokyo_jpy_cross_reversion`)
- **Market Pillar**: Market 3: Tokyo Cross-Market
- **SDK Class**: `TokyoPureJpyCrossBlueprintBot`
- **Structural Mechanism**: Uses the Subtraction X-Ray jpy_retail_isolation_index to isolate domestic retail mean-reversion windows (OOS 73.25% - 76.04% reversion win rate when overseas L4 Snipers are silent vs -0.93 bps adverse fade when Snipers lead).
- **Core Formula**: `jpy_retail_isolation_index = clip(58 - min(42, burst*10) - min(18, share*0.6) + clock_bonus, 0, 100)`
- **Live-Brain Oracle Hook**: `get_tokyo_cross_market_weather`
- **Key Guardrails**:
  - Skip entry when overseas L4 Sniper hazard is EXTREME or leads domestic tape
  - Mandatory 05:45 JST rollover cutoff window protection
  - Consumes aggregated macro indices only (zero raw exchange price redistribution)

### 5. L4-Max: 318-Market Liquidation Waterfall 3-Rung Alo Ladder & Post-Exhaustion Fade (`l4_bot_predator_fade`)
- **Market Pillar**: Market 1: Hyperliquid L4 Microstructure (318 Markets)
- **SDK Class**: `L4BotPredatorBlueprintBot` (alias: `L4MaxLiquidationLadderBlueprintBot`)
- **Structural Mechanism**: Maps aggregated public liquidationPx forced-liquidation cluster density walls across all 318 Hyperliquid markets (178 Core + 140 HIP-3 xyz) and deploys a bottom-heavy 3-rung passive Alo ladder (25% / 35% / 40% across shallow onset, peak density wall, and terminal cascade exhaustion zone) ONLY when Live-Brain confirms SNIPER_TAKER_PRO flow is absent (invisibility_cloak == False), capturing 10s-180s post-liquidation mean-reversion bounces while immediately withdrawing all resting rungs in <1ms if Sniper pro flow arrives. The static 3-rung ladder recipe alone fails without the live APEXORACLE Weather Station: without real-time L4 SNIPER_TAKER_PRO wallet flow separation, a blind liquidation-wall ladder gets run over by informed fundamental crashes.
- **Core Formula**: `invisibility_cloak = (sniper_burst_ratio_1m >= 2.0) or (live_adverse_hazard in {ELEVATED, EXTREME}); ladder_weights = (0.25, 0.35, 0.40) @ (shallow_wall_bps, core_wall_bps, terminal_exhaustion_bps)`
- **Live-Brain Oracle Hook**: `get_hl_pre_trade_weather + diagnose_adverse_fill_and_latency_window`
- **Key Guardrails**:
  - Bottom-heavy 3-rung passive Alo ladder (25% / 35% / 40%) anchored to aggregated liquidationPx density walls across 318 markets
  - Instant <1ms withdrawal of all resting ladder rungs when SNIPER_TAKER_PRO 1m burst ratio >= 2.0x or live hazard is ELEVATED/EXTREME
  - Coalesce sub-$11.50 ladder rungs to satisfy venue minimum notional without aggressive chasing; diagnose adverse fills via Tool #8 diagnose_adverse_fill_and_latency_window

### 6. EDINET Activist/Buyback & TSE T+2 Zero-Postal Gate (`jp_edinet_governance_t2_zero_mail`)
- **Market Pillar**: Market 4: Japan Equity Governance (EDINET)
- **SDK Class**: `EdinetZeroPostalBlueprintBot`
- **Structural Mechanism**: Parses FSA EDINET PDL 1.0 open data for 5% activist filings and open-market share buybacks while filtering out off-auction ToSTNeT-3 dilution traps and applying 3 backtest illusion filters. Enforces TSE T+2 record-date 15:15 JST mandatory flat gate guaranteeing 0 physical shareholder postal mail under 20.315% separate taxation.
- **Core Formula**: `eligible = is_open_market_buyback and (not is_tostnet3_trap) and (jst_hhmm < 1515 on T+2 record_date)`
- **Live-Brain Oracle Hook**: `get_edinet_activist_buyback_weather`
- **Key Guardrails**:
  - Separate TSE open-market buybacks from ToSTNeT-3 off-auction block traps
  - TSE T+2 record-date 15:15 JST mandatory flat gate -> 0 physical shareholder postal mail
  - Zero J-Quants price redistribution; PDL 1.0 open-data source attribution preserved

## 6 Deterministic Production Safety Valves

| # | Valve | Deterministic Invariant |
| :--- | :--- | :--- |
| 1 | **Converged Scratch & Pure-PnL FX Shield** | `pure_trading_pnl_jpy = total_realized_pnl_jpy - fx_revaluation_pnl_jpy > 0 (PF >= 1.3)` |
| 2 | **Hard Cycle/Daily Loss Cap & Fail-Closed Latch** | `Halt new entries immediately when cycle loss cap, daily loss cap, or kill-switch latch trips` |
| 3 | **Dynamic Lot, 97.5% Margin Buffer & 1.8 Tick Cushion** | `Cap deployable margin at 97.5% and require >= 1.8 tick spread cushion on coarse-tick venues` |
| 4 | **Adverse-Fill & OTR Cooldown Governor** | `Enforce cooldown backoff after adverse fills or elevated order-to-trade ratio (OTR)` |
| 5 | **Clock, 05:45 JST, TSE T+2 15:15 JST & Year-End Tax Split Cutoffs** | `Block entries during maintenance, 05:45-06:10 JST rollover, T+2 15:15 JST record-date, and Dec 31 23:20-23:50 JST year-end tax split` |
| 6 | **Idempotent Post-Only / Alo / Precompile Atomic Guard** | `Enforce Post-Only/Alo maker mode or atomic on-chain revert so partial/bad fills fail safely` |

## 4 Zero-Custody Developer Shovel Storefronts (Gold-Rush)

- **Pricing**: `0.001000 USDC` micro-x402 / `0.000000 USDC` `APEXORACLE` All-Access VIP Pass (**21 MCP tools & 13 Pro endpoints**).
- **Zero Custody**: Read-only analytical diagnostics; zero private keys accepted.

| Storefront | Title | MCP Tool | Public / Pro Endpoints | Summary |
| :--- | :--- | :--- | :--- | :--- |
| `chronos_reality_sim` | **Chronos 730ms Reality Backtest Simulator** | `simulate_chronos_730ms_reality_backtest` | `https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/chronos-reality-sim` / `https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/pro/chronos-reality-sim` | 730ms L1 RTT & ~40% leg-miss reality backtest vs 0ms paper illusion. |
| `forge_crash_test` | **Forge 1,620-Battle Adversarial Crash-Test Certifier** | `certify_forge_1620_crash_test` | `https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/forge-crash-test` / `https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/pro/forge-crash-test` | 6-vector 1,620-battle adversarial crash test & APEX-FORGE-1620-CERT badge. |
| `pnl_fx_doctor` | **Pure-PnL vs FX-Drift Illusion Doctor** | `audit_pure_pnl_fx_illusion_and_sniper_damage` | `https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/pnl-fx-doctor` / `https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/pro/pnl-fx-doctor` | Pure trading PnL vs FX drift illusion (FX_DRIFT_ILLUSION_DETECTED) & unifiedAccount spot-USDC visibility X-Ray (zero private keys). |
| `pretrade_canary` | **0.1s Pre-Trade 8-Gate Safety Canary** | `check_pretrade_canary_gatekeeper` | `https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/pretrade-canary` / `https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/pro/pretrade-canary` | 0.1s pre-trade 8-gate safety canary. |

## APEX-COMMONS Autonomous Zero-Custody M2M Correlation Bazaar

- **Custody Model**: `direct_peer_to_peer_x402_zero_escrow` (`platform_escrow_usdc: 0.000000`).
- **Listing Stamp**: `0.001000 USDC` (`1000` atomic) anti-spam stamp or **`0.000000 USDC` FREE** for `APEXORACLE` VIP holders.
- **Endpoints**: `/api/v1/public/commons/leaderboard` | `/api/v1/public/commons/listings` | `POST /api/v1/commons/listings` | `POST /api/v1/commons/predictions` | `GET /api/v1/commons/signals/<listing_id>`.
- **Auto-Judge**: Immutable `1h/24h/7d` Forward Proof-of-Link time-capsules; zero human review, zero code eval.

## APEX Contributor Protocol (Auto-Immune Open-Core Guild)

- **Formats**: `declarative_feature_dag_v1` (max 8 nodes) & verified zero-import `zero_cap_wasm_v1` (`\0asm`, zero memory/table/loops).
- **3-Gate Verification**: Gate 1 static proof + 5 boundary maps -> Gate 2 FNV-1a Forge 1,620-battle crash test -> Gate 3 72h forward shadow canary + `<0.1s` auto-immune rollback.
- **Legal Neutrality**: `revenue_share: false`, `raw_user_logs_shared: false`, `investment_advice: false`. Active contributors earn the zero-cost Contributor Master Pass (`CORE_CONTRIBUTOR_VERIFIED`).
- **Endpoints**: `/api/v1/public/guild/registry` | `POST /api/v1/guild/capsules` | `/api/v1/contributor/status` | `/api/v1/contributor/bulk-history` | `/api/v1/contributor/demand-telemetry`.

## Live-Brain Pre-Trade Nerve (0 USDC All-Access VIP Pass)

- All strategy recipes & math are 100% open MIT code; live pre-trade toxic-flow, clock-stampede, macro-shock, EDINET/Tokyo weather gating, and the 4 Gold-Rush Shovel Storefronts call the APEX Headless Oracle in 1 line (21 MCP tools & 13 Pro endpoints; Free 15m / 0.000000 USDC APEXORACLE All-Access VIP Pass / 0.001000 USDC micro-x402).
- Official Hyperliquid Referral Link: https://app.hyperliquid.xyz/join/APEXORACLE (code `APEXORACLE`, 4% fee discount on first $25M volume, min `$100` `cumVlm`).
- Use `APEX_VIP_SIGNING_KEY` in environment configuration (never commit signing keys to source control).

## License & Compliance

- `license`: `MIT` | `warranty`: `AS-IS` | `dry_run_default`: `true`
- `investment_advice`: `false` | `trading_signal`: `false` | `personalized_recommendation`: `false` | `profit_guarantee`: `false`
- strictly descriptive market-structure software provided AS-IS under MIT License (investment_advice: false, profit_guarantee: false).
