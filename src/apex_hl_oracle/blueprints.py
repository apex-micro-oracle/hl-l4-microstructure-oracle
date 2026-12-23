"""Six MIT/AS-IS Dry-Run Strategy Blueprints across 4 Markets (Open-APEX v1.2.0).

Every blueprint bot enforces:
1. `dry_run=True` by default (raises `LiveExecutionDisabledByDefaultError` if `dry_run=False`
   without an explicit caller-supplied `execution_sink`).
2. Step 1 fail-closed Live-Brain oracle gating via `self.live_brain.evaluate_live_brain_gate(...)`.
3. Deterministic 6-valve safety enforcement via `self.safety_policy.evaluate(...)`.

Strictly descriptive market-structure software provided AS-IS under MIT License
(investment_advice: False, trading_signal: False, profit_guarantee: False).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Tuple

from apex_hl_oracle._crypto import hyperevm_precompile_address
from apex_hl_oracle.client import ApexOracleClient, LiveBrainGateVerdict
from apex_hl_oracle.safety import CycleStateSnapshot, SixSafetyValvesPolicy

ExecutionSinkFn = Callable[["BlueprintOrderIntent"], Dict[str, Any]]


class LiveExecutionDisabledByDefaultError(RuntimeError):
    """Raised when `dry_run=False` is requested without an explicit user `execution_sink`."""


@dataclass(frozen=True)
class BlueprintOrderIntent:
    strategy_id: str
    action: str
    market: str
    symbol: str
    order_mode: str
    metrics: Dict[str, Any]
    reasons: Tuple[str, ...]
    live_brain_verdict: Dict[str, Any]
    safety_decision: Dict[str, Any]
    dry_run: bool = True
    investment_advice: bool = False
    trading_signal: bool = False
    profit_guarantee: bool = False

    def to_dict(self) -> Dict[str, Any]:
        return {
            "strategy_id": self.strategy_id,
            "action": self.action,
            "market": self.market,
            "symbol": self.symbol,
            "order_mode": self.order_mode,
            "metrics": dict(self.metrics),
            "reasons": list(self.reasons),
            "live_brain_verdict": dict(self.live_brain_verdict),
            "safety_decision": dict(self.safety_decision),
            "dry_run": self.dry_run,
            "investment_advice": self.investment_advice,
            "trading_signal": self.trading_signal,
            "profit_guarantee": self.profit_guarantee,
        }


class _BaseBlueprintBot:
    strategy_id: str = "base_blueprint"
    market: str = "hl_l4"

    def __init__(
        self,
        live_brain: Optional[ApexOracleClient] = None,
        safety_policy: Optional[SixSafetyValvesPolicy] = None,
        *,
        dry_run: bool = True,
        execution_sink: Optional[ExecutionSinkFn] = None,
    ) -> None:
        if not dry_run and execution_sink is None:
            raise LiveExecutionDisabledByDefaultError(
                "dry_run=False requires an explicit user-provided execution_sink callback"
            )
        self.live_brain = live_brain if live_brain is not None else ApexOracleClient()
        self.safety_policy = safety_policy if safety_policy is not None else SixSafetyValvesPolicy()
        self.dry_run = bool(dry_run)
        self.execution_sink = execution_sink

    def _finalize(
        self,
        *,
        symbol: str,
        action: str,
        order_mode: str,
        metrics: Dict[str, Any],
        reasons: Tuple[str, ...],
        gate: LiveBrainGateVerdict,
        safety_dict: Dict[str, Any],
    ) -> BlueprintOrderIntent:
        intent = BlueprintOrderIntent(
            strategy_id=self.strategy_id,
            action=action,
            market=self.market,
            symbol=symbol,
            order_mode=order_mode,
            metrics=metrics,
            reasons=reasons,
            live_brain_verdict=gate.to_dict(),
            safety_decision=safety_dict,
            dry_run=self.dry_run,
        )
        if not self.dry_run and self.execution_sink is not None and action.startswith("DRY_RUN_") is False:
            self.execution_sink(intent)
        return intent

    def _blocked_intent(
        self,
        *,
        symbol: str,
        order_mode: str,
        metrics: Dict[str, Any],
        gate: LiveBrainGateVerdict,
        safety_dict: Dict[str, Any],
        extra_reasons: Tuple[str, ...] = (),
        action: str = "BLOCKED_BY_LIVE_BRAIN_OR_SAFETY",
    ) -> BlueprintOrderIntent:
        reasons = tuple(gate.veto_reasons) + tuple(safety_dict.get("triggered_valves") or ()) + extra_reasons
        return BlueprintOrderIntent(
            strategy_id=self.strategy_id,
            action=action,
            market=self.market,
            symbol=symbol,
            order_mode=order_mode,
            metrics=metrics,
            reasons=reasons,
            live_brain_verdict=gate.to_dict(),
            safety_decision=safety_dict,
            dry_run=self.dry_run,
        )


class S1DispersionBlueprintBot(_BaseBlueprintBot):
    """Market 1: S1 Mode 2 HIP-3 Synthetic Equity Dispersion Basket (Mode 1 isolated/disabled)."""

    strategy_id = "s1_equity_dispersion_basket"
    market = "hl_l4"

    def evaluate_cycle(
        self,
        *,
        symbol: str = "xyz:XYZ100",
        dispersion_z: float = 1.85,
        mode: int = 2,
        min_dispersion_z: float = 1.2,
        safety_state: Optional[CycleStateSnapshot] = None,
    ) -> BlueprintOrderIntent:
        gate = self.live_brain.evaluate_live_brain_gate(self.strategy_id, coin=symbol, market=self.market)
        state = safety_state or CycleStateSnapshot(order_mode="ALO_POST_ONLY")
        safety = self.safety_policy.evaluate(state)
        metrics = {"dispersion_z": float(dispersion_z), "mode": int(mode)}
        if mode != 2:
            return self._blocked_intent(
                symbol=symbol,
                order_mode="ALO_POST_ONLY",
                metrics=metrics,
                gate=gate,
                safety_dict=safety.to_dict(),
                extra_reasons=("VETO_S1_MODE_1_DIRECTIONAL_DISABLED",),
            )
        if not gate.allow_entry or not safety.allow:
            return self._blocked_intent(
                symbol=symbol,
                order_mode="ALO_POST_ONLY",
                metrics=metrics,
                gate=gate,
                safety_dict=safety.to_dict(),
            )
        if abs(dispersion_z) < min_dispersion_z:
            return self._blocked_intent(
                symbol=symbol,
                order_mode="ALO_POST_ONLY",
                metrics=metrics,
                gate=gate,
                safety_dict=safety.to_dict(),
                extra_reasons=("WAIT_DISPERSION_BELOW_THRESHOLD",),
                action="HOLD_NEUTRAL",
            )
        return self._finalize(
            symbol=symbol,
            action="DRY_RUN_POST_DISPERSION_ALO" if self.dry_run else "POST_DISPERSION_ALO",
            order_mode="ALO_POST_ONLY",
            metrics=metrics,
            reasons=("S1_MODE2_DISPERSION_OK",),
            gate=gate,
            safety_dict=safety.to_dict(),
        )


class SigmaPrecompileBlueprintBot(_BaseBlueprintBot):
    """Market 1/2: Sigma (Σ) HyperEVM Read-Precompile Atomic Arbitrage (zero bad fills)."""

    strategy_id = "sigma_hyperevm_precompile_atomic"
    market = "hl_l4"

    def evaluate_cycle(
        self,
        *,
        symbol: str = "HYPE",
        core_precompile_px: float = 25.12,
        amm_exec_px: float = 25.00,
        gas_cost_usd: float = 0.006,
        hedge_fee_usd: float = 0.015,
        min_profit_usd: float = 0.02,
        safety_state: Optional[CycleStateSnapshot] = None,
    ) -> BlueprintOrderIntent:
        gate = self.live_brain.evaluate_live_brain_gate(self.strategy_id, coin=symbol, market=self.market)
        state = safety_state or CycleStateSnapshot(order_mode="PRECOMPILE_ATOMIC_REVERT")
        safety = self.safety_policy.evaluate(state)
        net_edge = float(core_precompile_px) - float(amm_exec_px) - float(gas_cost_usd) - float(hedge_fee_usd)
        metrics = {
            "precompile_bbo_address": hyperevm_precompile_address(0x0806),
            "precompile_oracle_address": hyperevm_precompile_address(0x0807),
            "precompile_spot_address": hyperevm_precompile_address(0x0808),
            "net_edge_usd": round(net_edge, 6),
            "min_profit_usd": float(min_profit_usd),
        }
        if not gate.allow_entry or not safety.allow:
            return self._blocked_intent(
                symbol=symbol,
                order_mode="PRECOMPILE_ATOMIC_REVERT",
                metrics=metrics,
                gate=gate,
                safety_dict=safety.to_dict(),
            )
        if net_edge <= float(min_profit_usd):
            return self._blocked_intent(
                symbol=symbol,
                order_mode="PRECOMPILE_ATOMIC_REVERT",
                metrics=metrics,
                gate=gate,
                safety_dict=safety.to_dict(),
                extra_reasons=("AUTO_REVERT_ZERO_BAD_FILL",),
                action="AUTO_REVERT_ZERO_BAD_FILL",
            )
        return self._finalize(
            symbol=symbol,
            action="DRY_RUN_ATOMIC_PRECOMPILE_SWAP" if self.dry_run else "ATOMIC_PRECOMPILE_SWAP",
            order_mode="PRECOMPILE_ATOMIC_REVERT",
            metrics=metrics,
            reasons=("PRECOMPILE_ATOMIC_EDGE_POSITIVE",),
            gate=gate,
            safety_dict=safety.to_dict(),
        )


class LambdaNegativeFeeBlueprintBot(_BaseBlueprintBot):
    """Market 3: Lambda (Λ) Tokyo Pure-JPY Negative-Fee Maker Harvester."""

    strategy_id = "lambda_domestic_neg_fee_harvester"
    market = "tokyo"

    def evaluate_cycle(
        self,
        *,
        symbol: str = "BTC/JPY",
        maker_rebate_bps: float = -2.0,
        hedge_fee_bps: float = 0.0,
        slippage_bps: float = 0.2,
        safety_state: Optional[CycleStateSnapshot] = None,
    ) -> BlueprintOrderIntent:
        gate = self.live_brain.evaluate_live_brain_gate(self.strategy_id, coin=symbol, market=self.market)
        state = safety_state or CycleStateSnapshot(spread_in_ticks=2.2, jst_hhmm=1200, order_mode="POST_ONLY")
        safety = self.safety_policy.evaluate(
            state,
            require_tick_cushion=True,
            enforce_tokyo_rollover_cutoff=True,
        )
        net_rebate_bps = abs(float(maker_rebate_bps)) - float(hedge_fee_bps) - float(slippage_bps)
        metrics = {
            "net_rebate_bps": round(net_rebate_bps, 4),
            "spread_in_ticks": float(state.spread_in_ticks),
            "fx_exposure_pct": 0.0,
        }
        if not gate.allow_entry or not safety.allow or net_rebate_bps <= 0.0:
            extra = ("VETO_NET_REBATE_NON_POSITIVE",) if net_rebate_bps <= 0.0 else ()
            return self._blocked_intent(
                symbol=symbol,
                order_mode="POST_ONLY",
                metrics=metrics,
                gate=gate,
                safety_dict=safety.to_dict(),
                extra_reasons=extra,
            )
        return self._finalize(
            symbol=symbol,
            action="DRY_RUN_POST_NEG_FEE_MAKER" if self.dry_run else "POST_NEG_FEE_MAKER",
            order_mode="POST_ONLY",
            metrics=metrics,
            reasons=("LAMBDA_NEGATIVE_FEE_OK",),
            gate=gate,
            safety_dict=safety.to_dict(),
        )


class TokyoPureJpyCrossBlueprintBot(_BaseBlueprintBot):
    """Market 3: Tokyo Pure-JPY Cross Subtraction X-Ray Reversion."""

    strategy_id = "tokyo_jpy_cross_reversion"
    market = "tokyo"

    def evaluate_cycle(
        self,
        *,
        symbol: str = "BTC/JPY",
        min_isolation_index: float = 55.0,
        safety_state: Optional[CycleStateSnapshot] = None,
    ) -> BlueprintOrderIntent:
        gate = self.live_brain.evaluate_live_brain_gate(self.strategy_id, coin=symbol, market=self.market)
        state = safety_state or CycleStateSnapshot(jst_hhmm=1400, order_mode="POST_ONLY")
        safety = self.safety_policy.evaluate(state, enforce_tokyo_rollover_cutoff=True)
        tw = gate.raw_weather.get("tokyo_cross_market_weather") if isinstance(gate.raw_weather, dict) else {}
        tw_map = tw if isinstance(tw, dict) else {}
        iso_idx = float(tw_map.get("jpy_retail_isolation_index") or 0.0)
        metrics = {"jpy_retail_isolation_index": iso_idx, "min_isolation_index": float(min_isolation_index)}
        if not gate.allow_entry or not safety.allow or iso_idx < float(min_isolation_index):
            extra = ("VETO_ISOLATION_INDEX_BELOW_THRESHOLD",) if iso_idx < float(min_isolation_index) else ()
            return self._blocked_intent(
                symbol=symbol,
                order_mode="POST_ONLY",
                metrics=metrics,
                gate=gate,
                safety_dict=safety.to_dict(),
                extra_reasons=extra,
            )
        return self._finalize(
            symbol=symbol,
            action="DRY_RUN_TOKYO_ISOLATED_REVERSION" if self.dry_run else "TOKYO_ISOLATED_REVERSION",
            order_mode="POST_ONLY",
            metrics=metrics,
            reasons=("SUBTRACTION_XRAY_ISOLATED_OK",),
            gate=gate,
            safety_dict=safety.to_dict(),
        )


def compute_l4_max_three_rung_ladder(
    ref_price: float,
    *,
    side: str = "LONG",
    total_lot_usd: float = 220.0,
    shallow_wall_bps: float = 16.0,
    core_wall_bps: float = 32.0,
    terminal_wall_bps: float = 54.0,
    weights: Tuple[float, float, float] = (0.25, 0.35, 0.40),
    min_rung_notional_usd: float = 11.5,
) -> Dict[str, Any]:
    """Compute a bottom-heavy 3-rung passive `Alo` ladder with sub-$11.5 coalescing.

    Pure Python stdlib helper for the L4-Max 318-market liquidation waterfall strategy.
    """
    px = float(ref_price)
    if px <= 0.0:
        raise ValueError("ref_price must be positive")
    lot_usd = float(total_lot_usd)
    if lot_usd <= 0.0:
        raise ValueError("total_lot_usd must be positive")
    side_raw = str(side or "LONG").strip().upper()
    if side_raw in ("BUY", "LONG", "BID"):
        side_norm = "LONG"
    elif side_raw in ("SELL", "SHORT", "ASK"):
        side_norm = "SHORT"
    else:
        raise ValueError("side must be LONG or SHORT")

    if len(weights) != 3:
        raise ValueError("weights must contain 3 positive values")
    w_vals = [float(w) for w in weights]
    if any(w <= 0.0 for w in w_vals):
        raise ValueError("weights must contain 3 positive values")
    w_sum = sum(w_vals)
    w_norm = [w / w_sum for w in w_vals]

    min_notional = max(0.0, float(min_rung_notional_usd))
    s_bps = max(0.1, float(shallow_wall_bps))
    c_bps = max(s_bps, float(core_wall_bps))
    t_bps = max(c_bps, float(terminal_wall_bps))
    bps_list = [s_bps, c_bps, t_bps]
    zones = ["shallow_onset", "core_wall", "terminal_exhaustion"]

    rungs: List[Dict[str, Any]] = []
    for idx in range(3):
        bps = bps_list[idx]
        if side_norm == "LONG":
            limit_px = px * (1.0 - bps / 10_000.0)
        else:
            limit_px = px * (1.0 + bps / 10_000.0)
        rungs.append(
            {
                "rung_id": idx + 1,
                "zone": zones[idx],
                "wall_bps": round(bps, 2),
                "limit_price": round(limit_px, 6),
                "notional_usd": lot_usd * w_norm[idx],
            }
        )

    while len(rungs) > 1 and any(r["notional_usd"] < min_notional for r in rungs):
        if rungs[0]["notional_usd"] < min_notional:
            rungs[1]["notional_usd"] += rungs[0]["notional_usd"]
            rungs.pop(0)
        else:
            merge_idx = next(i for i, r in enumerate(rungs) if r["notional_usd"] < min_notional)
            target_idx = merge_idx + 1 if merge_idx + 1 < len(rungs) else merge_idx - 1
            rungs[target_idx]["notional_usd"] += rungs[merge_idx]["notional_usd"]
            rungs.pop(merge_idx)

    final_rungs: List[Dict[str, Any]] = []
    for idx, r in enumerate(rungs, start=1):
        ntl = float(r["notional_usd"])
        lpx = float(r["limit_price"])
        final_rungs.append(
            {
                "rung_id": idx,
                "zone": r["zone"],
                "wall_bps": r["wall_bps"],
                "limit_price": lpx,
                "notional_usd": round(ntl, 2),
                "weight": round(ntl / lot_usd, 4),
                "size": round(ntl / lpx, 8) if lpx > 0.0 else 0.0,
                "order_mode": "ALO_POST_ONLY",
            }
        )

    return {
        "side": side_norm,
        "ref_price": round(px, 6),
        "total_lot_usd": round(lot_usd, 2),
        "min_rung_notional_usd": round(min_notional, 2),
        "order_mode": "ALO_POST_ONLY",
        "coalesced": len(final_rungs) < 3,
        "active_rungs_count": len(final_rungs),
        "meets_min_notional": all(r["notional_usd"] >= min_notional for r in final_rungs),
        "rungs": final_rungs,
    }


class L4BotPredatorBlueprintBot(_BaseBlueprintBot):
    """Market 1: L4-Max 318-market liquidation waterfall 3-rung Alo ladder & post-exhaustion fade."""

    strategy_id = "l4_bot_predator_fade"
    market = "hl_l4"
    universe_markets_count = 318

    def evaluate_cycle(
        self,
        *,
        symbol: str = "BTC",
        sniper_burst_ratio_1m: float = 0.8,
        clock_exhaustion_confirmed: bool = True,
        ref_price: float = 100.0,
        side: str = "LONG",
        total_lot_usd: float = 220.0,
        shallow_wall_bps: float = 16.0,
        core_wall_bps: float = 32.0,
        terminal_wall_bps: float = 54.0,
        safety_state: Optional[CycleStateSnapshot] = None,
    ) -> BlueprintOrderIntent:
        gate = self.live_brain.evaluate_live_brain_gate(self.strategy_id, coin=symbol, market=self.market)
        state = safety_state or CycleStateSnapshot(order_mode="ALO_POST_ONLY")
        safety = self.safety_policy.evaluate(state)
        cloak_active = float(sniper_burst_ratio_1m) >= 2.0
        ladder = compute_l4_max_three_rung_ladder(
            ref_price,
            side=side,
            total_lot_usd=total_lot_usd,
            shallow_wall_bps=shallow_wall_bps,
            core_wall_bps=core_wall_bps,
            terminal_wall_bps=terminal_wall_bps,
        )
        metrics = {
            "universe_markets_count": self.universe_markets_count,
            "sniper_burst_ratio_1m": float(sniper_burst_ratio_1m),
            "invisibility_cloak_active": cloak_active,
            "clock_exhaustion_confirmed": bool(clock_exhaustion_confirmed),
            "ladder_rungs": ladder["rungs"],
            "ladder_plan": ladder,
        }
        if not gate.allow_entry or not safety.allow or cloak_active or not clock_exhaustion_confirmed:
            extra = []
            if cloak_active:
                extra.append("VETO_INVISIBILITY_CLOAK_SNIPER_BURST")
            if not clock_exhaustion_confirmed:
                extra.append("WAIT_CLOCK_STAMPEDE_EXHAUSTION")
            return self._blocked_intent(
                symbol=symbol,
                order_mode="ALO_POST_ONLY",
                metrics=metrics,
                gate=gate,
                safety_dict=safety.to_dict(),
                extra_reasons=tuple(extra),
            )
        return self._finalize(
            symbol=symbol,
            action="DRY_RUN_POST_EXHAUSTION_FADE_ALO" if self.dry_run else "POST_EXHAUSTION_FADE_ALO",
            order_mode="ALO_POST_ONLY",
            metrics=metrics,
            reasons=("L4_POST_EXHAUSTION_CALM",),
            gate=gate,
            safety_dict=safety.to_dict(),
        )

    def evaluate_liquidation_ladder(
        self,
        *,
        symbol: str = "BTC",
        ref_price: float = 100.0,
        side: str = "LONG",
        total_lot_usd: float = 220.0,
        shallow_wall_bps: float = 16.0,
        core_wall_bps: float = 32.0,
        terminal_wall_bps: float = 54.0,
        weights: Tuple[float, float, float] = (0.25, 0.35, 0.40),
        min_rung_notional_usd: float = 11.5,
        liq_cluster_usd: float = 250_000.0,
        min_liq_cluster_usd: float = 50_000.0,
        sniper_burst_ratio_1m: float = 0.8,
        safety_state: Optional[CycleStateSnapshot] = None,
    ) -> BlueprintOrderIntent:
        """Evaluate the L4-Max 3-rung passive Alo liquidation-waterfall ladder with fail-closed gating."""
        gate = self.live_brain.evaluate_live_brain_gate(self.strategy_id, coin=symbol, market=self.market)
        state = safety_state or CycleStateSnapshot(order_mode="ALO_POST_ONLY")
        safety = self.safety_policy.evaluate(state)
        cloak_active = float(sniper_burst_ratio_1m) >= 2.0
        cluster_ok = float(liq_cluster_usd) >= float(min_liq_cluster_usd)
        ladder = compute_l4_max_three_rung_ladder(
            ref_price,
            side=side,
            total_lot_usd=total_lot_usd,
            shallow_wall_bps=shallow_wall_bps,
            core_wall_bps=core_wall_bps,
            terminal_wall_bps=terminal_wall_bps,
            weights=weights,
            min_rung_notional_usd=min_rung_notional_usd,
        )
        metrics: Dict[str, Any] = {
            "universe_markets_count": self.universe_markets_count,
            "sniper_burst_ratio_1m": float(sniper_burst_ratio_1m),
            "invisibility_cloak_active": cloak_active,
            "liq_cluster_usd": round(float(liq_cluster_usd), 2),
            "min_liq_cluster_usd": round(float(min_liq_cluster_usd), 2),
            "ladder_coalesced": ladder["coalesced"],
            "ladder_active_rungs_count": ladder["active_rungs_count"],
            "ladder_rungs": ladder["rungs"],
            "ladder_plan": ladder,
        }
        if not gate.allow_entry or not safety.allow or cloak_active or not cluster_ok:
            extra = []
            if cloak_active:
                extra.append("VETO_INVISIBILITY_CLOAK_SNIPER_BURST")
            if not cluster_ok:
                extra.append("VETO_LIQ_CLUSTER_BELOW_THRESHOLD")
            return self._blocked_intent(
                symbol=symbol,
                order_mode="ALO_POST_ONLY",
                metrics=metrics,
                gate=gate,
                safety_dict=safety.to_dict(),
                extra_reasons=tuple(extra),
                action="HOLD_VETO",
            )
        return self._finalize(
            symbol=symbol,
            action="DRY_RUN_L4_MAX_3RUNG_LIQ_LADDER_ALO" if self.dry_run else "L4_MAX_3RUNG_LIQ_LADDER_ALO",
            order_mode="ALO_POST_ONLY",
            metrics=metrics,
            reasons=("L4_MAX_3RUNG_LIQ_LADDER_READY",),
            gate=gate,
            safety_dict=safety.to_dict(),
        )


class L4MaxLiquidationLadderBlueprintBot(L4BotPredatorBlueprintBot):
    """Explicit alias subclass for the L4-Max 318-market 3-rung liquidation waterfall ladder bot."""


class EdinetZeroPostalBlueprintBot(_BaseBlueprintBot):
    """Market 4: FSA EDINET activist/buyback with ToSTNeT-3 filter & TSE T+2 15:15 JST zero-postal gate."""

    strategy_id = "jp_edinet_governance_t2_zero_mail"
    market = "edinet"

    def evaluate_cycle(
        self,
        *,
        symbol: str = "TSE:DEMO",
        is_open_market_buyback: bool = True,
        is_tostnet3_trap: bool = False,
        safety_state: Optional[CycleStateSnapshot] = None,
    ) -> BlueprintOrderIntent:
        gate = self.live_brain.evaluate_live_brain_gate(self.strategy_id, coin=symbol, market=self.market)
        state = safety_state or CycleStateSnapshot(jst_hhmm=1030, is_tse_t2_record_date=False, order_mode="POST_ONLY")
        safety = self.safety_policy.evaluate(state, enforce_edinet_t2_cutoff=True)
        metrics = {
            "is_open_market_buyback": bool(is_open_market_buyback),
            "is_tostnet3_trap": bool(is_tostnet3_trap),
            "is_tse_t2_record_date": bool(state.is_tse_t2_record_date),
            "jst_hhmm": int(state.jst_hhmm),
            "zero_postal_mail_guaranteed": bool(not state.is_tse_t2_record_date or state.jst_hhmm < 1515),
        }
        if not gate.allow_entry or not safety.allow or is_tostnet3_trap or not is_open_market_buyback:
            extra = []
            if is_tostnet3_trap:
                extra.append("VETO_TOSTNET3_OFF_AUCTION_TRAP")
            if not is_open_market_buyback:
                extra.append("VETO_NOT_OPEN_MARKET_BUYBACK")
            return self._blocked_intent(
                symbol=symbol,
                order_mode="POST_ONLY",
                metrics=metrics,
                gate=gate,
                safety_dict=safety.to_dict(),
                extra_reasons=tuple(extra),
            )
        return self._finalize(
            symbol=symbol,
            action="DRY_RUN_EDINET_GOVERNANCE_ENTRY" if self.dry_run else "EDINET_GOVERNANCE_ENTRY",
            order_mode="POST_ONLY",
            metrics=metrics,
            reasons=("EDINET_ZERO_POSTAL_GATE_OK",),
            gate=gate,
            safety_dict=safety.to_dict(),
        )
