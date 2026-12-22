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
from typing import Any, Callable, Dict, Optional, Tuple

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


class L4BotPredatorBlueprintBot(_BaseBlueprintBot):
    """Market 1: Post-exhaustion passive Alo fade with instant Sniper invisibility cloak."""

    strategy_id = "l4_bot_predator_fade"
    market = "hl_l4"

    def evaluate_cycle(
        self,
        *,
        symbol: str = "BTC",
        sniper_burst_ratio_1m: float = 0.8,
        clock_exhaustion_confirmed: bool = True,
        safety_state: Optional[CycleStateSnapshot] = None,
    ) -> BlueprintOrderIntent:
        gate = self.live_brain.evaluate_live_brain_gate(self.strategy_id, coin=symbol, market=self.market)
        state = safety_state or CycleStateSnapshot(order_mode="ALO_POST_ONLY")
        safety = self.safety_policy.evaluate(state)
        cloak_active = float(sniper_burst_ratio_1m) >= 2.0
        metrics = {
            "sniper_burst_ratio_1m": float(sniper_burst_ratio_1m),
            "invisibility_cloak_active": cloak_active,
            "clock_exhaustion_confirmed": bool(clock_exhaustion_confirmed),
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
