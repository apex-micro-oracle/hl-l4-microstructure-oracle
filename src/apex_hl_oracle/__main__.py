"""CLI entry point for `apex-hl-oracle` (pure Python 3.9+ stdlib)."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any, Dict, Mapping, Optional, Sequence

from apex_hl_oracle import (
    OPEN_APEX_VERSION,
    ApexOracleClient,
    EdinetZeroPostalBlueprintBot,
    L4BotPredatorBlueprintBot,
    LambdaNegativeFeeBlueprintBot,
    S1DispersionBlueprintBot,
    SigmaPrecompileBlueprintBot,
    TokyoPureJpyCrossBlueprintBot,
)


def _offline_calm_mock_transport(url: str, headers: Mapping[str, str], body_bytes: Optional[bytes] = None) -> Dict[str, Any]:
    _ = (url, headers, body_bytes)
    return {
        "data_tier": "offline_demo_dry_run",
        "coin_toxic_flow_weather": {
            "coins": [{"coin": "BTC", "live_adverse_hazard": "CALM", "sniper_burst_ratio": 0.9}]
        },
        "live_toxic_burst_radar": {"window_1m": {"adverse_hazard_level": "CALM", "sniper_burst_vs_baseline_ratio": 0.9}},
        "tokyo_cross_market_weather": {
            "jpy_retail_isolation_index": 64.0,
            "clock_regime": "CALM_INTRADAY",
            "realtime_overseas_sniper_hazard": "CALM",
        },
        "polygon_macro_weather": {"macro_regime": "CALM_CONSENSUS", "macro_shock_index": 12.0},
        "edinet_activist_buyback_weather": {"tostnet3_off_auction_trap": False},
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="apex-hl-oracle", description="Open-APEX 4-Market Blueprint & Live-Brain SDK CLI.")
    parser.add_argument("--base-url", default="", help="Override oracle base URL.")
    sub = parser.add_subparsers(dest="cmd")

    sub.add_parser("blueprint", help="Print the 4-market Open-Blueprint summary JSON.")
    p_gate = sub.add_parser("gate", help="Evaluate the Live-Brain pre-trade gate.")
    p_gate.add_argument("--coin", default="BTC")
    p_gate.add_argument("--market", default="hl_l4")

    p_aut = sub.add_parser("autopsy", help="Call Tool #8 diagnose_adverse_fill_and_latency_window.")
    p_aut.add_argument("--coin", default="BTC")
    p_aut.add_argument("--timestamp", default="")

    sub.add_parser("demo-dry-run", help="Run all 6 MIT Blueprint bots locally in dry-run mode (offline mock).")

    args = parser.parse_args(argv)
    cmd = args.cmd or "blueprint"
    client = ApexOracleClient(base_url=args.base_url) if args.base_url else ApexOracleClient()

    if cmd == "blueprint":
        out = {
            "package": "apex-hl-oracle",
            "version": OPEN_APEX_VERSION,
            "schema_version": "open-apex-4market-blueprint-v1",
            "license": "MIT",
            "warranty": "AS-IS",
            "dry_run_default": True,
            "investment_advice": False,
            "strategies_count": 6,
            "markets_count": 4,
            "safety_valves_count": 6,
            "endpoints": {
                "open_blueprint_html": f"{client.base_url}/open-blueprint",
                "open_blueprint_json": f"{client.base_url}/api/v1/public/open-blueprint",
                "mcp_endpoint": f"{client.base_url}/mcp",
                "llms_full_txt": f"{client.base_url}/llms-full.txt",
            },
        }
    elif cmd == "gate":
        out = client.evaluate_live_brain_gate("cli_gate", coin=args.coin, market=args.market).to_dict()
    elif cmd == "autopsy":
        out = client.diagnose_adverse_fill_window(coin=args.coin, timestamp=args.timestamp)
    elif cmd == "demo-dry-run":
        demo_client = ApexOracleClient(transport=_offline_calm_mock_transport)
        out = {
            "mode": "demo_dry_run_offline_mock",
            "dry_run": True,
            "investment_advice": False,
            "results": [
                S1DispersionBlueprintBot(demo_client).evaluate_cycle().to_dict(),
                SigmaPrecompileBlueprintBot(demo_client).evaluate_cycle().to_dict(),
                LambdaNegativeFeeBlueprintBot(demo_client).evaluate_cycle().to_dict(),
                TokyoPureJpyCrossBlueprintBot(demo_client).evaluate_cycle().to_dict(),
                L4BotPredatorBlueprintBot(demo_client).evaluate_cycle().to_dict(),
                EdinetZeroPostalBlueprintBot(demo_client).evaluate_cycle().to_dict(),
            ],
        }
    else:
        parser.print_help()
        return 1

    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
