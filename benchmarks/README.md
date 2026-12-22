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

- Remote MCP (`streamable-http`): `https://apex-headless-oracle.apex-micro-oracle.workers.dev/mcp` (8 tools; free `diagnose_adverse_fill_and_latency_window` autopsy)
- Open-Blueprint HTML / JSON: `https://apex-headless-oracle.apex-micro-oracle.workers.dev/open-blueprint` | `https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/open-blueprint`
- Optional 0 USDC All-Access VIP Pass (+4% HL fee discount): https://app.hyperliquid.xyz/join/APEXORACLE (code `APEXORACLE`)

## Compliance & Attribution

- Source attribution (Market 4): Japan Financial Services Agency EDINET Public Disclosure Open Data (PDL 1.0). Zero J-Quants price redistribution.
- `license: mit` | `warranty: AS-IS` | `investment_advice: false` | `profit_guarantee: false`
