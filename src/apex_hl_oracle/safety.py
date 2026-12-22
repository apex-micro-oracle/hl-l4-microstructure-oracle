"""Six Deterministic Production Safety Valves (Open-APEX Pure Stdlib Reference).

Strictly descriptive market-structure software provided AS-IS under MIT License
(investment_advice: False, trading_signal: False, profit_guarantee: False).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple


@dataclass(frozen=True)
class SafetyConfig:
    max_cycle_loss_jpy: float = 350.0
    max_daily_loss_jpy: float = 2_000.0
    min_profit_factor_gate: float = 1.3
    max_margin_utilization_pct: float = 97.5
    min_tick_cushion: float = 1.8
    max_otr_ratio: float = 25.0
    min_adverse_cooldown_sec: float = 10.0


@dataclass(frozen=True)
class CycleStateSnapshot:
    total_realized_pnl_jpy: float = 0.0
    fx_revaluation_pnl_jpy: float = 0.0
    profit_factor_pure: float = 1.66
    cycle_loss_jpy: float = 0.0
    daily_loss_jpy: float = 0.0
    kill_switch_latched: bool = False
    margin_utilization_pct: float = 20.0
    spread_in_ticks: float = 2.5
    order_to_trade_ratio: float = 5.0
    seconds_since_last_adverse_fill: float = 999.0
    jst_hhmm: int = 1200
    is_maintenance: bool = False
    is_tse_t2_record_date: bool = False
    is_dec31_tax_window: bool = False
    order_mode: str = "ALO_POST_ONLY"


@dataclass(frozen=True)
class SafetyValveDecision:
    allow: bool
    triggered_valves: Tuple[str, ...]
    pure_trading_pnl_jpy: float

    def to_dict(self) -> Dict[str, object]:
        return {
            "allow": self.allow,
            "triggered_valves": list(self.triggered_valves),
            "pure_trading_pnl_jpy": round(self.pure_trading_pnl_jpy, 4),
        }


def evaluate_pure_trading_pnl_gate(
    total_realized_pnl_jpy: float,
    fx_revaluation_pnl_jpy: float,
    profit_factor_pure: float,
    *,
    min_pf: float = 1.3,
) -> Dict[str, object]:
    """Separate FX drift illusion: require pure_trading_pnl_jpy > 0 and PF >= min_pf."""
    pure_pnl = float(total_realized_pnl_jpy) - float(fx_revaluation_pnl_jpy)
    passed = pure_pnl > 0.0 and float(profit_factor_pure) >= float(min_pf)
    return {
        "pure_trading_pnl_jpy": round(pure_pnl, 4),
        "profit_factor_pure": float(profit_factor_pure),
        "passed": passed,
    }


class SixSafetyValvesPolicy:
    """Deterministic evaluator for all 6 Open-APEX production safety valves."""

    def __init__(self, config: SafetyConfig | None = None) -> None:
        self.config = config or SafetyConfig()

    def evaluate(
        self,
        state: CycleStateSnapshot,
        *,
        require_pure_pnl_gate: bool = False,
        require_tick_cushion: bool = False,
        enforce_tokyo_rollover_cutoff: bool = False,
        enforce_edinet_t2_cutoff: bool = False,
    ) -> SafetyValveDecision:
        triggers: List[str] = []
        pure_pnl = float(state.total_realized_pnl_jpy) - float(state.fx_revaluation_pnl_jpy)

        # Valve 1: Converged Scratch & Pure-PnL FX Shield
        if require_pure_pnl_gate and (pure_pnl <= 0.0 or state.profit_factor_pure < self.config.min_profit_factor_gate):
            triggers.append("VALVE_1_PURE_PNL_FX_SHIELD")

        # Valve 2: Hard Cycle/Daily Loss Cap & Fail-Closed Latch
        if (
            state.kill_switch_latched
            or state.cycle_loss_jpy >= self.config.max_cycle_loss_jpy
            or state.daily_loss_jpy >= self.config.max_daily_loss_jpy
        ):
            triggers.append("VALVE_2_HARD_LOSS_CAP_OR_LATCH")

        # Valve 3: 97.5% Margin Ceiling & 1.8 Tick Coarse-Tick Cushion
        if state.margin_utilization_pct > self.config.max_margin_utilization_pct:
            triggers.append("VALVE_3_MARGIN_BUFFER_CEILING")
        if require_tick_cushion and state.spread_in_ticks < self.config.min_tick_cushion:
            triggers.append("VALVE_3_COARSE_TICK_CUSHION")

        # Valve 4: Adverse-Fill & OTR Cooldown Governor
        if (
            state.order_to_trade_ratio > self.config.max_otr_ratio
            or state.seconds_since_last_adverse_fill < self.config.min_adverse_cooldown_sec
        ):
            triggers.append("VALVE_4_ADVERSE_OR_OTR_COOLDOWN")

        # Valve 5: Clock / Maintenance / 05:45 JST / TSE T+2 15:15 JST / Year-End Tax Split
        if state.is_maintenance:
            triggers.append("VALVE_5_MAINTENANCE_CUTOFF")
        if enforce_tokyo_rollover_cutoff and 545 <= state.jst_hhmm <= 610:
            triggers.append("VALVE_5_TOKYO_0545_ROLLOVER_CUTOFF")
        if enforce_edinet_t2_cutoff and state.is_tse_t2_record_date and state.jst_hhmm >= 1515:
            triggers.append("VALVE_5_TSE_T2_1515_ZERO_POSTAL_CUTOFF")
        if state.is_dec31_tax_window and 2320 <= state.jst_hhmm <= 2350:
            triggers.append("VALVE_5_YEAR_END_TAX_SPLIT_CUTOFF")

        # Valve 6: Idempotent Post-Only / Alo / Precompile Atomic Guard
        allowed_modes = {"ALO_POST_ONLY", "POST_ONLY", "PRECOMPILE_ATOMIC_REVERT", "MAKER_PASSIVE"}
        if str(state.order_mode or "").upper() not in allowed_modes:
            triggers.append("VALVE_6_NON_ATOMIC_OR_TAKER_BLOCKED")

        return SafetyValveDecision(
            allow=len(triggers) == 0,
            triggered_valves=tuple(triggers),
            pure_trading_pnl_jpy=pure_pnl,
        )
