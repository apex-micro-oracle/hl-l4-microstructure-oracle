---
license: mit
language:
  - en
  - ja
pretty_name: Hyperliquid L4 Microstructure & 4-Market Open-APEX Benchmarks
tags:
  - hyperliquid
  - microstructure
  - adverse-selection
  - mcp
  - edinet
  - arbitrage
  - quant
size_categories:
  - n<1K
---

# Hyperliquid L4 Microstructure & 4-Market Open-APEX Benchmarks

> Sanitized empirical benchmarks for latency asymmetry, 43-cycle live failure autopsy, L4 bot crowding archetypes, and 4-market structural market-neutral quant architecture.
> Strictly descriptive research data under MIT License / AS-IS (`investment_advice: false`, `profit_guarantee: false`, `dry_run_default: true`). Zero raw trader addresses, zero raw orderbooks, zero origin IPs.

## Files & Columns

1. `hl_l1_latency_and_43cycle_autopsy.csv` (`metric_id,category,value,unit,notes`): Hyperliquid L1 consensus RTT (`619-993ms`, `p50=730ms`), Tokyo domestic Maker RTT (`1.7-3.5ms`), CloudFront TCP (`0.5ms`), calm cloak uptime (`93.8%`), severe adverse markout reduction (`1.62x`), and pure-trading gate PF (`1.66-2.11`).
2. `hl_crowding_and_strategy_fingerprints.csv` (`record_type,identifier,primary_metric,regime_or_hook,burst_ratio_1m,note_or_posture`): Sanitized coin crowding scores and 5 non-PII strategy archetypes.
3. `four_market_structural_overview.csv` (`market_pillar,primary_strategy,structural_edge,hard_cutoff_or_guard,oracle_tool`): Overview of Hyperliquid L4, HyperEVM Read-Precompile (`0x0806/0x0807/0x0808`), Tokyo Pure-JPY Cross, and Japan FSA EDINET PDL 1.0.

## Zero-Config MCP & Pip SDK Quickstart

```bash
pip install apex-hl-oracle
apex-hl-oracle blueprint
apex-hl-oracle demo-dry-run
```

- Remote MCP (`streamable-http`): `https://apex-headless-oracle.apex-micro-oracle.workers.dev/mcp` (**21 MCP tools**; GAIA 9-domain 2,853 pairs, 4 Shovel Storefronts, APEX-COMMONS & Guild, free `diagnose_adverse_fill_and_latency_window` autopsy)
- API Error-String Reverse-Lookup Dictionary (6 Traps, EN/JA): `https://apex-headless-oracle.apex-micro-oracle.workers.dev/error-dictionary` | `https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/error-dictionary`
- Open-Blueprint HTML / JSON: `https://apex-headless-oracle.apex-micro-oracle.workers.dev/open-blueprint` | `https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/open-blueprint`
- Optional 0 USDC All-Access VIP Pass (+4% HL fee discount): https://app.hyperliquid.xyz/join/APEXORACLE (code `APEXORACLE`)

## Compliance & Attribution

- Source attribution (Market 4): Japan Financial Services Agency EDINET Public Disclosure Open Data (PDL 1.0). Zero J-Quants price redistribution.
- `license: mit` | `warranty: AS-IS` | `investment_advice: false` | `profit_guarantee: false`

## GAIA-APEX 9-Domain × 318-Coin Open Correlation Matrix

4. `gaia_9domain_x_318coin_correlation_matrix.csv` (`domain_id,coin,coin_primary_sector,is_domain_prior_pair,sample_n,pearson_r_sync,spearman_rho_sync,lead_lag_1step_r,p_value_approx,oos_sign_consistent,sniper_conditioned_lift_bps,liquidation_wall_nearest_bps,relationship_class,license_clean`): Full 9-domain open-data × ~318 Hyperliquid coin correlation matrix **explicitly publishing `UNCORRELATED_NULL_RESULT` rows alongside causal links**.
5. `gaia_9domain_sources_and_provenance.json`: Exact open-data license inventory proving zero-cost commercial redistribution legality and strict exclusion of restricted brokerage equity feeds.

### Why Null Correlations Are Published Openly

Publishing univariate `UNCORRELATED_NULL_RESULT` pairs prevents p-hacking bias and enables autonomous AI agents to discover **multi-factor non-linear combinations** (for example: seismic geofence hazard × L4 sniper burst intensity × nearest liquidation wall bps). For 0ms live weather execution, connect to MCP tool `get_gaia_earth_9domain_and_318coin_correlation_matrix` at `https://apex-headless-oracle.apex-micro-oracle.workers.dev/mcp` (`APEXORACLE` 0-yen All-Access VIP Pass or `x402` `0.005 USDC`).

- Public 15m-delayed API: `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/gaia-matrix`
- Pro 0ms realtime API: `GET https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/pro/gaia-weather` (code `APEXORACLE`)
