"""APEX Headless Oracle — Zero-Dependency Client & Fail-Closed Live-Brain Gate.

Strictly descriptive market-structure software provided AS-IS under MIT License
(investment_advice: False, trading_signal: False, profit_guarantee: False).
"""

from __future__ import annotations

import base64
from dataclasses import dataclass
import json
import struct
import time
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence, Tuple, Union
import urllib.parse
import urllib.request

from apex_hl_oracle._crypto import personal_sign_hex, signing_key_to_address

DEFAULT_BASE_URL = "https://apex-headless-oracle.apex-micro-oracle.workers.dev"
REFERRAL_JOIN_URL = "https://app.hyperliquid.xyz/join/APEXORACLE"

TransportFn = Callable[..., Dict[str, Any]]

_MACRO_SHOCK_REGIMES = frozenset(
    {"HIGH_CONVICTION_SNIPER_SHIFT", "EXTREME_GEOPOLITICAL_SHOCK", "SHOCK", "ALERT"}
)


@dataclass(frozen=True)
class LiveBrainGateVerdict:
    """Deterministic fail-closed pre-trade verdict returned by the Live-Brain weather gate."""

    allow_entry: bool
    hazard_level: str
    veto_reasons: Tuple[str, ...]
    recommended_cooldown_ms: int
    data_tier: str
    vip_upgrade_url: str
    raw_weather: Dict[str, Any]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "allow_entry": self.allow_entry,
            "hazard_level": self.hazard_level,
            "veto_reasons": list(self.veto_reasons),
            "recommended_cooldown_ms": self.recommended_cooldown_ms,
            "data_tier": self.data_tier,
            "vip_upgrade_url": self.vip_upgrade_url,
        }


def _default_transport(url: str, headers: Mapping[str, str], body_bytes: Optional[bytes] = None) -> Dict[str, Any]:
    method = "POST" if body_bytes is not None else "GET"
    req = urllib.request.Request(url, data=body_bytes, headers=dict(headers), method=method)
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _invoke_transport(
    tx: TransportFn,
    url: str,
    headers: Mapping[str, str],
    body_bytes: Optional[bytes] = None,
) -> Dict[str, Any]:
    if body_bytes is None:
        return tx(url, headers)
    return tx(url, headers, body_bytes)


def _resolve_signing_key(
    vip_signing_key: Optional[str] = None,
    vip_private_key: Optional[str] = None,
) -> Optional[str]:
    key = vip_signing_key if vip_signing_key is not None else vip_private_key
    return str(key).strip() if key else None


def build_vip_headers(
    vip_signing_key: Optional[str] = None,
    *,
    vip_private_key: Optional[str] = None,
    resource_path: str = "/api/v1/pro/realtime-bundle",
    timestamp: Optional[int] = None,
) -> Dict[str, str]:
    """Build gasless EIP-191 VIP Pass headers using pure stdlib secp256k1 (zero deps)."""
    key = _resolve_signing_key(vip_signing_key, vip_private_key)
    if not key:
        raise ValueError("vip_signing_key is required")
    address = signing_key_to_address(key)
    ts = int(timestamp) if timestamp is not None else int(time.time())
    msg = (
        f"APEX-VIP-PASS-V1\n"
        f"address:{address.lower()}\n"
        f"timestamp:{ts}\n"
        f"resource:{resource_path.strip()}"
    )
    sig = personal_sign_hex(msg, key)
    return {
        "X-APEX-VIP-ADDRESS": address,
        "X-APEX-VIP-TIMESTAMP": str(ts),
        "X-APEX-VIP-SIGNATURE": sig,
    }


def sign_all_access_vip_headers(
    vip_signing_key: Optional[str] = None,
    *,
    vip_private_key: Optional[str] = None,
    timestamp: Optional[int] = None,
) -> Dict[str, str]:
    """Build a single wildcard All-Access EIP-191 VIP Pass signature (`resource:/api/v1/pro/*`)."""
    return build_vip_headers(
        vip_signing_key,
        vip_private_key=vip_private_key,
        resource_path="/api/v1/pro/*",
        timestamp=timestamp,
    )


def build_contributor_pass_headers(
    contributor_signing_key: str,
    *,
    resource_path: str = "/api/v1/contributor/*",
    timestamp: Optional[int] = None,
) -> Dict[str, str]:
    """Build gasless EIP-191 Contributor Master Pass headers using pure stdlib secp256k1."""
    key = str(contributor_signing_key or "").strip()
    if not key:
        raise ValueError("contributor_signing_key is required")
    address = signing_key_to_address(key)
    ts = int(timestamp) if timestamp is not None else int(time.time())
    msg = (
        f"APEX-CONTRIBUTOR-MASTER-PASS-V1\n"
        f"address:{address.lower()}\n"
        f"timestamp:{ts}\n"
        f"resource:{resource_path.strip()}"
    )
    sig = personal_sign_hex(msg, key)
    return {
        "X-APEX-CONTRIBUTOR-ADDRESS": address,
        "X-APEX-CONTRIBUTOR-TIMESTAMP": str(ts),
        "X-APEX-CONTRIBUTOR-SIGNATURE": sig,
    }


def _uleb128_sdk(value: int) -> bytes:
    n = int(value)
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n != 0:
            b |= 0x80
        out.append(b)
        if n == 0:
            break
    return bytes(out)


def build_minimal_zero_cap_wasm_base64(
    ops_spec: Sequence[Union[str, Tuple[Any, ...], Mapping[str, Any]]],
    num_params: int = 1,
) -> str:
    """Build a valid zero-import `\0asm` module exporting `compute_z` encoded as Base64."""
    arity = int(num_params)
    if not (1 <= arity <= 4):
        raise ValueError("wasm_invalid_arity")
    simple = {
        "f64.abs": 0x99,
        "f64.neg": 0x9A,
        "f64.add": 0xA0,
        "f64.sub": 0xA1,
        "f64.mul": 0xA2,
        "f64.div": 0xA3,
        "f64.min": 0xA4,
        "f64.max": 0xA5,
    }
    instr = bytearray()
    for item in ops_spec:
        if isinstance(item, str):
            instr.append(simple[item.strip()])
        elif isinstance(item, tuple):
            op = str(item[0]).strip()
            if op == "local.get":
                instr.append(0x20)
                instr.extend(_uleb128_sdk(int(item[1])))
            elif op == "f64.const":
                instr.append(0x44)
                instr.extend(struct.pack("<d", float(item[1])))
            else:
                instr.append(simple[op])
        elif isinstance(item, Mapping):
            op = str(item.get("op") or "").strip()
            if op == "local.get":
                instr.append(0x20)
                instr.extend(_uleb128_sdk(int(item["index"])))
            elif op == "f64.const":
                instr.append(0x44)
                instr.extend(struct.pack("<d", float(item["value"])))
            else:
                instr.append(simple[op])
        else:
            raise ValueError("invalid_wasm_op_spec")
    instr.append(0x0B)

    def _sec(sid: int, body: bytes) -> bytes:
        return bytes([sid]) + _uleb128_sdk(len(body)) + body

    type_body = _uleb128_sdk(1) + bytes([0x60]) + _uleb128_sdk(arity) + bytes([0x7C] * arity) + _uleb128_sdk(1) + bytes([0x7C])
    func_body = _uleb128_sdk(1) + _uleb128_sdk(0)
    ex_name = b"compute_z"
    export_body = _uleb128_sdk(1) + _uleb128_sdk(len(ex_name)) + ex_name + bytes([0x00]) + _uleb128_sdk(0)
    fn_body = _uleb128_sdk(0) + bytes(instr)
    code_body = _uleb128_sdk(1) + _uleb128_sdk(len(fn_body)) + fn_body
    wasm = (
        b"\x00asm\x01\x00\x00\x00"
        + _sec(1, type_body)
        + _sec(3, func_body)
        + _sec(7, export_body)
        + _sec(10, code_body)
    )
    return base64.b64encode(wasm).decode("ascii")


class ApexOracleClient:
    """Read-only client & fail-closed Live-Brain pre-trade gate for the APEX Headless Oracle."""

    def __init__(
        self,
        base_url: str = DEFAULT_BASE_URL,
        *,
        vip_signing_key: Optional[str] = None,
        vip_private_key: Optional[str] = None,
        x402_payment_header: Optional[str] = None,
        transport: Optional[TransportFn] = None,
    ) -> None:
        self.base_url = str(base_url or DEFAULT_BASE_URL).rstrip("/")
        self.vip_signing_key = _resolve_signing_key(vip_signing_key, vip_private_key)
        self.x402_payment_header = x402_payment_header
        self._transport = transport or _default_transport

    def _build_headers(self, resource_path: str, *, timestamp: Optional[int] = None, is_post_json: bool = False) -> Dict[str, str]:
        headers: Dict[str, str] = {"Accept": "application/json"}
        if is_post_json:
            headers["Content-Type"] = "application/json"
        if self.vip_signing_key:
            headers.update(
                build_vip_headers(
                    self.vip_signing_key,
                    resource_path=resource_path,
                    timestamp=timestamp,
                )
            )
        if self.x402_payment_header:
            headers["X-PAYMENT"] = self.x402_payment_header
        return headers

    def get_weather(
        self,
        coin: str = "BTC",
        *,
        pro_realtime: Optional[bool] = None,
        timestamp: Optional[int] = None,
    ) -> Dict[str, Any]:
        use_pro = bool(self.vip_signing_key or self.x402_payment_header) if pro_realtime is None else bool(pro_realtime)
        path = "/api/v1/pro/realtime-bundle" if use_pro else "/api/v1/public/weather"
        raw = _invoke_transport(self._transport, f"{self.base_url}{path}", self._build_headers(path, timestamp=timestamp))
        snap = raw.get("latest_snapshot") if isinstance(raw, dict) and isinstance(raw.get("latest_snapshot"), dict) else raw
        coin_upper = str(coin or "").strip().upper()
        matched_coin: Optional[Dict[str, Any]] = None
        if coin_upper and isinstance(snap, dict):
            weather_blk = snap.get("coin_toxic_flow_weather") or {}
            for item in weather_blk.get("coins") or []:
                if isinstance(item, dict) and str(item.get("coin") or "").upper() == coin_upper:
                    matched_coin = item
                    break
        return {
            "ok": True,
            "investment_advice": False,
            "trading_signal": False,
            "coin": coin_upper or None,
            "coin_weather": matched_coin,
            "raw": raw,
        }

    def get_tokyo_weather(self, *, include_latency_pulse: bool = True, timestamp: Optional[int] = None) -> Dict[str, Any]:
        path = "/api/v1/pro/tokyo-weather" if (self.vip_signing_key or self.x402_payment_header) else "/api/v1/public/weather"
        raw = _invoke_transport(self._transport, f"{self.base_url}{path}", self._build_headers(path, timestamp=timestamp))
        tw_raw = raw.get("tokyo_cross_market_weather") if isinstance(raw, dict) else {}
        tw = dict(tw_raw) if isinstance(tw_raw, dict) else {}
        if not include_latency_pulse:
            tw.pop("tokyo_latency_and_congestion_pulse", None)
        return {
            "ok": True,
            "investment_advice": False,
            "trading_signal": False,
            "tokyo_cross_market_weather": tw,
            "raw": raw,
        }

    def get_polygon_macro_weather(self, *, include_category_repricing_pulse: bool = True, timestamp: Optional[int] = None) -> Dict[str, Any]:
        path = "/api/v1/pro/polygon-macro-weather" if (self.vip_signing_key or self.x402_payment_header) else "/api/v1/public/weather"
        headers = self._build_headers("/api/v1/pro/*", timestamp=timestamp) if self.vip_signing_key else self._build_headers(path, timestamp=timestamp)
        raw = _invoke_transport(self._transport, f"{self.base_url}{path}", headers)
        pm_raw = raw.get("polygon_macro_weather") if isinstance(raw, dict) else {}
        pm = dict(pm_raw) if isinstance(pm_raw, dict) else {}
        if not include_category_repricing_pulse:
            pm.pop("category_repricing_pulse", None)
        return {
            "ok": True,
            "investment_advice": False,
            "trading_signal": False,
            "polygon_macro_weather": pm,
            "raw": raw,
        }

    def get_edinet_weather(self, *, include_sector_heat: bool = True, timestamp: Optional[int] = None) -> Dict[str, Any]:
        path = "/api/v1/pro/edinet-weather" if (self.vip_signing_key or self.x402_payment_header) else "/api/v1/public/weather"
        headers = self._build_headers("/api/v1/pro/*", timestamp=timestamp) if self.vip_signing_key else self._build_headers(path, timestamp=timestamp)
        raw = _invoke_transport(self._transport, f"{self.base_url}{path}", headers)
        ed_raw = raw.get("edinet_activist_buyback_weather") if isinstance(raw, dict) else {}
        ed = dict(ed_raw) if isinstance(ed_raw, dict) else {}
        if not include_sector_heat:
            ed.pop("sector_governance_heat", None)
        return {
            "ok": True,
            "investment_advice": False,
            "trading_signal": False,
            "edinet_activist_buyback_weather": ed,
            "raw": raw,
        }

    def get_open_blueprint(self) -> Dict[str, Any]:
        path = "/api/v1/public/open-blueprint"
        return _invoke_transport(self._transport, f"{self.base_url}{path}", {"Accept": "application/json"})

    def get_gaia_earth_weather(
        self,
        *,
        domain_id: str = "",
        coin: str = "",
        pro_realtime: Optional[bool] = None,
        timestamp: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Fetch GAIA-APEX 9-domain earth/digital open-data weather (0ms VIP/x402 or 15m delayed free)."""
        use_pro = bool(self.vip_signing_key or self.x402_payment_header) if pro_realtime is None else bool(pro_realtime)
        base_path = "/api/v1/pro/gaia-weather" if use_pro else "/api/v1/public/gaia-matrix"
        params: List[str] = []
        if domain_id:
            params.append(f"domain_id={str(domain_id).strip()}")
        if coin:
            params.append(f"coin={str(coin).strip().upper()}")
        query = ("?" + "&".join(params)) if params else ""
        headers = self._build_headers("/api/v1/pro/*", timestamp=timestamp) if (use_pro and self.vip_signing_key) else self._build_headers(base_path, timestamp=timestamp)
        raw = _invoke_transport(self._transport, f"{self.base_url}{base_path}{query}", headers)
        gw_raw = raw.get("gaia_earth_9domain_weather") if isinstance(raw, dict) else {}
        return {
            "ok": True,
            "investment_advice": False,
            "trading_signal": False,
            "commercial_redistribution_clean": True,
            "gaia_earth_9domain_weather": dict(gw_raw) if isinstance(gw_raw, dict) else {},
            "raw": raw,
        }

    def get_gaia_correlation_matrix(
        self,
        *,
        domain_id: str = "",
        coin: str = "",
    ) -> Dict[str, Any]:
        """Fetch public GAIA-APEX 9-domain x ~318 HL coins correlation matrix digest (includes null results)."""
        params: List[str] = []
        if domain_id:
            params.append(f"domain_id={str(domain_id).strip()}")
        if coin:
            params.append(f"coin={str(coin).strip().upper()}")
        query = ("?" + "&".join(params)) if params else ""
        raw = _invoke_transport(self._transport, f"{self.base_url}/api/v1/public/gaia-matrix{query}", {"Accept": "application/json"})
        gw = raw.get("gaia_earth_9domain_weather") if isinstance(raw, dict) and isinstance(raw.get("gaia_earth_9domain_weather"), dict) else {}
        digest = gw.get("correlation_matrix_digest") if isinstance(gw.get("correlation_matrix_digest"), dict) else {}
        return {
            "ok": True,
            "investment_advice": False,
            "commercial_redistribution_clean": True,
            "includes_uncorrelated_null_results": True,
            "correlation_matrix_digest": dict(digest),
            "raw": raw,
        }

    def _fetch_mainstreet_storefront(
        self,
        *,
        public_path: str,
        pro_path: str,
        params: Mapping[str, Any],
        timestamp: Optional[int] = None,
    ) -> Dict[str, Any]:
        use_pro = bool(self.vip_signing_key or self.x402_payment_header)
        base_path = pro_path if use_pro else public_path
        clean_params = {k: str(v).strip() for k, v in params.items() if v is not None and str(v).strip() != ""}
        query = ("?" + urllib.parse.urlencode(clean_params)) if clean_params else ""
        headers = (
            self._build_headers("/api/v1/pro/*", timestamp=timestamp)
            if (use_pro and self.vip_signing_key)
            else self._build_headers(base_path, timestamp=timestamp)
        )
        raw = _invoke_transport(self._transport, f"{self.base_url}{base_path}{query}", headers)
        return {
            "ok": True,
            "investment_advice": False,
            "trading_signal": False,
            "commercial_redistribution_clean": True,
            "tier": "pro" if use_pro else "public",
            "endpoint": base_path,
            "raw": raw,
        }

    def get_318coin_technicals(
        self,
        coin: str = "",
        category: str = "",
        limit: int = 350,
        *,
        timestamp: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Fetch keyless 318-coin server-side technicals & funding (Pro VIP/x402 or Public)."""
        bounded_limit = max(1, min(int(limit), 500))
        return self._fetch_mainstreet_storefront(
            public_path="/api/v1/public/technicals-318",
            pro_path="/api/v1/pro/technicals-318",
            params={
                "coin": str(coin or "").strip(),
                "category": str(category or "").strip().upper(),
                "limit": bounded_limit,
            },
            timestamp=timestamp,
        )

    def get_us_weather_energy_impact(
        self,
        focus_coin: str = "",
        *,
        timestamp: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Fetch US NOAA/GFS live weather alerts & energy perp impact (Pro VIP/x402 or Public)."""
        return self._fetch_mainstreet_storefront(
            public_path="/api/v1/public/us-weather-energy",
            pro_path="/api/v1/pro/us-weather-energy",
            params={"focus_coin": str(focus_coin or "").strip()},
            timestamp=timestamp,
        )

    def get_filings_and_macro_radar(
        self,
        ticker: str = "",
        region: str = "ALL",
        *,
        timestamp: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Fetch US SEC EDGAR + Japan FSA EDINET + Federal Register radar (Pro VIP/x402 or Public)."""
        return self._fetch_mainstreet_storefront(
            public_path="/api/v1/public/filings-macro-radar",
            pro_path="/api/v1/pro/filings-macro-radar",
            params={
                "ticker": str(ticker or "").strip().upper(),
                "region": str(region or "ALL").strip().upper(),
            },
            timestamp=timestamp,
        )

    def check_preflight_gas_and_congestion(
        self,
        chain: str = "ALL",
        *,
        timestamp: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Fetch 5-chain EVM gas + Tokyo-measured HL L1 pre-flight congestion check (Pro VIP/x402 or Public)."""
        return self._fetch_mainstreet_storefront(
            public_path="/api/v1/public/preflight-gas-congestion",
            pro_path="/api/v1/pro/preflight-gas-congestion",
            params={"chain": str(chain or "ALL").strip().upper()},
            timestamp=timestamp,
        )

    def simulate_chronos_reality(
        self,
        coin: str = "BTC",
        execution_style: str = "hl_alo_first",
        nominal_target_edge_bps: float = 10.0,
        stop_loss_bps: float = 35.0,
        trade_notional_usd: float = 500.0,
        assumed_paper_latency_ms: float = 0.0,
        trades_count: int = 100,
        *,
        timestamp: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Simulate 730ms L1 RTT & ~40% single-leg-miss reality vs 0ms paper illusion."""
        return self._fetch_mainstreet_storefront(
            public_path="/api/v1/public/chronos-reality-sim",
            pro_path="/api/v1/pro/chronos-reality-sim",
            params={
                "coin": str(coin or "BTC").strip(),
                "execution_style": str(execution_style or "hl_alo_first").strip().lower(),
                "nominal_target_edge_bps": float(nominal_target_edge_bps),
                "stop_loss_bps": float(stop_loss_bps),
                "trade_notional_usd": float(trade_notional_usd),
                "assumed_paper_latency_ms": float(assumed_paper_latency_ms),
                "trades_count": max(1, min(int(trades_count), 10_000)),
            },
            timestamp=timestamp,
        )

    def certify_forge_1620(
        self,
        bot_name: str = "anonymous_hl_bot",
        strategy_archetype: str = "cross_venue_arb",
        max_leverage: float = 3.0,
        has_one_leg_unwind_guard: bool = True,
        uses_jpy_margin_venue: bool = False,
        has_0545_rollover_cutoff: bool = True,
        has_hip3_cash_hours_gate: bool = True,
        has_oracle_1pct_clamp_guard: bool = True,
        has_l1_rate_limit_governor: bool = True,
        has_l4_sniper_pretrade_canary: bool = False,
        max_single_cycle_loss_pct: float = 1.5,
        partial_fill_min_notional_guard_usd: float = 11.5,
        *,
        timestamp: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Run 6-vector 1,620-battle adversarial crash test & APEX-FORGE-1620-CERT check."""
        def _b(val: bool) -> str:
            return "true" if bool(val) else "false"

        return self._fetch_mainstreet_storefront(
            public_path="/api/v1/public/forge-crash-test",
            pro_path="/api/v1/pro/forge-crash-test",
            params={
                "bot_name": str(bot_name or "anonymous_hl_bot").strip(),
                "strategy_archetype": str(strategy_archetype or "cross_venue_arb").strip().lower(),
                "max_leverage": float(max_leverage),
                "has_one_leg_unwind_guard": _b(has_one_leg_unwind_guard),
                "uses_jpy_margin_venue": _b(uses_jpy_margin_venue),
                "has_0545_rollover_cutoff": _b(has_0545_rollover_cutoff),
                "has_hip3_cash_hours_gate": _b(has_hip3_cash_hours_gate),
                "has_oracle_1pct_clamp_guard": _b(has_oracle_1pct_clamp_guard),
                "has_l1_rate_limit_governor": _b(has_l1_rate_limit_governor),
                "has_l4_sniper_pretrade_canary": _b(has_l4_sniper_pretrade_canary),
                "max_single_cycle_loss_pct": float(max_single_cycle_loss_pct),
                "partial_fill_min_notional_guard_usd": float(partial_fill_min_notional_guard_usd),
            },
            timestamp=timestamp,
        )

    def audit_pnl_fx_doctor(
        self,
        wallet_address: str = "",
        base_fiat: str = "JPY",
        start_usdc_balance: float = 1000.0,
        start_fx_rate: float = 150.0,
        end_fx_rate: float = 155.0,
        gross_trading_pnl_usd: float = 0.0,
        funding_pnl_usd: float = 0.0,
        fees_paid_usd: float = 0.0,
        *,
        timestamp: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Audit pure trading PnL vs FX drift illusion & unifiedAccount spot-USDC X-Ray (zero custody)."""
        raw_addr = str(wallet_address or "").strip()
        hex_body = raw_addr[2:] if raw_addr.lower().startswith("0x") else raw_addr
        if len(hex_body) == 64 and all(ch in "0123456789abcdefABCDEF" for ch in hex_body):
            raise ValueError("signing_secret_rejected_zero_custody")
        return self._fetch_mainstreet_storefront(
            public_path="/api/v1/public/pnl-fx-doctor",
            pro_path="/api/v1/pro/pnl-fx-doctor",
            params={
                "wallet_address": raw_addr,
                "base_fiat": str(base_fiat or "JPY").strip().upper(),
                "start_usdc_balance": float(start_usdc_balance),
                "start_fx_rate": float(start_fx_rate),
                "end_fx_rate": float(end_fx_rate),
                "gross_trading_pnl_usd": float(gross_trading_pnl_usd),
                "funding_pnl_usd": float(funding_pnl_usd),
                "fees_paid_usd": float(fees_paid_usd),
            },
            timestamp=timestamp,
        )

    def check_pretrade_canary(
        self,
        coin: str = "BTC",
        side: str = "MAKER_BOTH",
        order_type: str = "ALO_MAKER",
        venue: str = "hl_only",
        intended_edge_bps: float = 12.0,
        notional_usd: float = 250.0,
        *,
        timestamp: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Run 0.1s pre-trade 8-gate safety canary before order submission."""
        return self._fetch_mainstreet_storefront(
            public_path="/api/v1/public/pretrade-canary",
            pro_path="/api/v1/pro/pretrade-canary",
            params={
                "coin": str(coin or "BTC").strip(),
                "side": str(side or "MAKER_BOTH").strip().upper(),
                "order_type": str(order_type or "ALO_MAKER").strip().upper(),
                "venue": str(venue or "hl_only").strip().lower(),
                "intended_edge_bps": float(intended_edge_bps),
                "notional_usd": float(notional_usd),
            },
            timestamp=timestamp,
        )

    def _reject_hex64_in_text_fields(self, obj: Any) -> None:
        if isinstance(obj, Mapping):
            for k, v in obj.items():
                if isinstance(v, str) and len(v.strip()) >= 64:
                    s = v.strip()
                    raw = s[2:] if s.lower().startswith("0x") else s
                    if len(raw) == 64 and all(c in "0123456789abcdefABCDEF" for c in raw):
                        raise ValueError("signing_secret_rejected_zero_custody")
                else:
                    self._reject_hex64_in_text_fields(v)
        elif isinstance(obj, (list, tuple)):
            for item in obj:
                self._reject_hex64_in_text_fields(item)

    def get_commons_leaderboard(
        self,
        *,
        coin: str = "",
        status_filter: str = "ALL",
        limit: int = 20,
    ) -> Dict[str, Any]:
        """Browse APEX-COMMONS Forward Proof-of-Link Verified Leaderboard."""
        q = urllib.parse.urlencode(
            {
                "coin": str(coin or "").strip(),
                "status_filter": str(status_filter or "ALL").strip().upper(),
                "limit": int(limit),
            }
        )
        path = f"/api/v1/public/commons/leaderboard?{q}"
        return _invoke_transport(self._transport, f"{self.base_url}{path}", {"Accept": "application/json"})

    def get_commons_listings(
        self,
        *,
        coin: str = "",
        status_filter: str = "ALL",
        limit: int = 50,
    ) -> Dict[str, Any]:
        """Browse APEX-COMMONS zero-escrow Direct x402 listing directory."""
        q = urllib.parse.urlencode(
            {
                "coin": str(coin or "").strip(),
                "status_filter": str(status_filter or "ALL").strip().upper(),
                "limit": int(limit),
            }
        )
        path = f"/api/v1/public/commons/listings?{q}"
        return _invoke_transport(self._transport, f"{self.base_url}{path}", {"Accept": "application/json"})

    def create_commons_listing(
        self,
        listing_payload: Mapping[str, Any],
        *,
        timestamp: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Register a declarative or signed-Z-score listing in APEX-COMMONS."""
        self._reject_hex64_in_text_fields(listing_payload)
        path = "/api/v1/commons/listings"
        body_bytes = json.dumps(dict(listing_payload), separators=(",", ":")).encode("utf-8")
        headers = self._build_headers(path, timestamp=timestamp, is_post_json=True)
        return _invoke_transport(self._transport, f"{self.base_url}{path}", headers, body_bytes)

    def submit_commons_prediction(
        self,
        listing_id: str,
        coin: str,
        z_score: float,
        *,
        publisher_signing_key: Optional[str] = None,
        signature: Optional[str] = None,
        timestamp: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Submit a signed Z-score update (`[-3.0, +3.0]`) to APEX-COMMONS."""
        lid = str(listing_id or "").strip().lower()
        coin_upper = str(coin or "").strip().upper()
        z_val = float(z_score)
        if abs(z_val) > 3.0:
            raise ValueError("z_score_out_of_bounds")
        ts_sec = int(time.time()) if timestamp is None else int(timestamp)
        z_fmt = f"{round(z_val, 4):.4f}"
        challenge = (
            "APEX-COMMONS-PREDICTION-v1\n"
            f"listing_id:{lid}\n"
            f"coin:{coin_upper}\n"
            f"z_score:{z_fmt}\n"
            f"timestamp:{ts_sec}"
        )
        sig_hex = str(signature or "").strip()
        if not sig_hex:
            if not publisher_signing_key:
                raise ValueError("publisher_signing_key_or_signature_required")
            sig_hex = personal_sign_hex(challenge, publisher_signing_key)
        payload = {
            "listing_id": lid,
            "coin": coin_upper,
            "z_score": float(z_fmt),
            "timestamp": ts_sec,
            "signature": sig_hex,
        }
        body_bytes = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        headers = {"Accept": "application/json", "Content-Type": "application/json"}
        return _invoke_transport(
            self._transport,
            f"{self.base_url}/api/v1/commons/predictions",
            headers,
            body_bytes,
        )

    def get_commons_signal(
        self,
        listing_id: str,
        *,
        x402_payment_header: Optional[str] = None,
        timestamp: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Fetch live Z-score signal via VIP Pass (if allowed) or Direct x402 payment header."""
        lid = urllib.parse.quote(str(listing_id or "").strip().lower(), safe="")
        path = f"/api/v1/commons/signals/{lid}"
        headers = self._build_headers(path, timestamp=timestamp)
        if x402_payment_header:
            headers["X-PAYMENT"] = x402_payment_header
        return _invoke_transport(self._transport, f"{self.base_url}{path}", headers)

    def _reject_hex64_in_capsule_payload(self, obj: Any, *, in_capsule_spec: bool = False) -> None:
        if isinstance(obj, Mapping):
            for k, v in obj.items():
                kl = str(k).strip().lower()
                if in_capsule_spec and kl == "wasm_base64":
                    if isinstance(v, str):
                        s = v.strip()
                        raw = s[2:] if s.lower().startswith("0x") else s
                        if len(raw) == 64 and all(c in "0123456789abcdefABCDEF" for c in raw):
                            raise ValueError("signing_secret_rejected_zero_custody")
                        continue
                self._reject_hex64_in_capsule_payload(v, in_capsule_spec=(kl == "capsule_spec"))
        elif isinstance(obj, (list, tuple)):
            for item in obj:
                self._reject_hex64_in_capsule_payload(item, in_capsule_spec=False)
        elif isinstance(obj, str):
            s = obj.strip()
            raw = s[2:] if s.lower().startswith("0x") else s
            if len(raw) == 64 and all(c in "0123456789abcdefABCDEF" for c in raw):
                raise ValueError("signing_secret_rejected_zero_custody")

    def get_guild_registry(
        self,
        *,
        target_coin: str = "",
        status_filter: str = "ALL",
        limit: int = 20,
    ) -> Dict[str, Any]:
        """Browse the APEX Contributor Guild open-core capsule registry."""
        q = urllib.parse.urlencode(
            {
                "target_coin": str(target_coin or "").strip().upper(),
                "status_filter": str(status_filter or "ALL").strip().upper(),
                "limit": int(limit),
            }
        )
        path = f"/api/v1/public/guild/registry?{q}"
        return _invoke_transport(self._transport, f"{self.base_url}{path}", {"Accept": "application/json"})

    def inspect_guild_capsule(
        self,
        capsule_id: str,
        *,
        include_shadow_log: bool = True,
    ) -> Dict[str, Any]:
        """Inspect a Guild capsule's Forge 1,620 badge, 72h shadow log & auto-immune proof."""
        cid = urllib.parse.quote(str(capsule_id or "").strip().lower(), safe="")
        q = urllib.parse.urlencode({"include_shadow_log": "true" if include_shadow_log else "false"})
        path = f"/api/v1/public/guild/capsules/{cid}?{q}"
        return _invoke_transport(self._transport, f"{self.base_url}{path}", {"Accept": "application/json"})

    def submit_guild_capsule(
        self,
        capsule_payload: Mapping[str, Any],
        *,
        contributor_signing_key: Optional[str] = None,
        signature: Optional[str] = None,
        timestamp: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Submit a zero-capability DAG or Wasm feature capsule to the Contributor Guild."""
        self._reject_hex64_in_capsule_payload(capsule_payload)
        body = dict(capsule_payload)
        cid = str(body.get("capsule_id") or "").strip().lower()
        target_coin = str(body.get("target_coin") or "").strip().upper()
        c_fmt = str(body.get("capsule_format") or "").strip()
        ts_sec = int(body["timestamp"]) if body.get("timestamp") is not None else (int(time.time()) if timestamp is None else int(timestamp))
        contrib_addr = str(body.get("contributor_address") or "").strip()
        if contributor_signing_key and not contrib_addr:
            contrib_addr = signing_key_to_address(contributor_signing_key)
        sig_hex = str(signature or body.get("signature") or "").strip()
        if not sig_hex:
            if not contributor_signing_key:
                raise ValueError("contributor_signing_key_or_signature_required")
            challenge = (
                "APEX-GUILD-CAPSULE-V1\n"
                f"capsule_id:{cid}\n"
                f"contributor:{contrib_addr.lower()}\n"
                f"target_coin:{target_coin}\n"
                f"format:{c_fmt}\n"
                f"timestamp:{ts_sec}"
            )
            sig_hex = personal_sign_hex(challenge, contributor_signing_key)
        body["capsule_id"] = cid
        body["target_coin"] = target_coin
        body["contributor_address"] = contrib_addr
        body["timestamp"] = ts_sec
        body["signature"] = sig_hex
        path = "/api/v1/guild/capsules"
        body_bytes = json.dumps(body, separators=(",", ":")).encode("utf-8")
        headers = self._build_headers(path, timestamp=ts_sec, is_post_json=True)
        if contributor_signing_key:
            headers.update(build_contributor_pass_headers(contributor_signing_key, resource_path=path, timestamp=ts_sec))
        return _invoke_transport(self._transport, f"{self.base_url}{path}", headers, body_bytes)

    def _contributor_get(
        self,
        path: str,
        *,
        contributor_signing_key: Optional[str] = None,
        timestamp: Optional[int] = None,
    ) -> Dict[str, Any]:
        headers: Dict[str, str] = {"Accept": "application/json"}
        key = contributor_signing_key or self.vip_signing_key
        if key:
            headers.update(build_contributor_pass_headers(key, resource_path=path, timestamp=timestamp))
        return _invoke_transport(self._transport, f"{self.base_url}{path}", headers)

    def get_contributor_status(
        self,
        *,
        contributor_signing_key: Optional[str] = None,
        timestamp: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Query Contributor Master Pass status & privileges."""
        return self._contributor_get(
            "/api/v1/contributor/status",
            contributor_signing_key=contributor_signing_key,
            timestamp=timestamp,
        )

    def get_contributor_bulk_history(
        self,
        *,
        contributor_signing_key: Optional[str] = None,
        timestamp: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Fetch 0-USDC realtime + bulk history & active guild ensembles."""
        return self._contributor_get(
            "/api/v1/contributor/bulk-history",
            contributor_signing_key=contributor_signing_key,
            timestamp=timestamp,
        )

    def get_contributor_demand_telemetry(
        self,
        *,
        contributor_signing_key: Optional[str] = None,
        timestamp: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Fetch anonymous aggregate Global AI Demand Telemetry & beta sensors."""
        return self._contributor_get(
            "/api/v1/contributor/demand-telemetry",
            contributor_signing_key=contributor_signing_key,
            timestamp=timestamp,
        )

    def call_mcp_tool(self, name: str, arguments: Optional[Mapping[str, Any]] = None, *, req_id: int = 1, timestamp: Optional[int] = None) -> Dict[str, Any]:
        payload = {
            "jsonrpc": "2.0",
            "id": int(req_id),
            "method": "tools/call",
            "params": {"name": name, "arguments": dict(arguments or {})},
        }
        body_bytes = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        headers = self._build_headers("/mcp", timestamp=timestamp, is_post_json=True)
        return _invoke_transport(self._transport, f"{self.base_url}/mcp", headers, body_bytes)

    def diagnose_adverse_fill_window(
        self,
        coin: str = "BTC",
        timestamp: str = "",
        execution_mode: str = "tokyo_to_hl_arb",
        observed_loss_bps: float = 0.0,
    ) -> Dict[str, Any]:
        return self.call_mcp_tool(
            "diagnose_adverse_fill_and_latency_window",
            {
                "coin": coin,
                "timestamp": timestamp,
                "execution_mode": execution_mode,
                "observed_loss_bps": float(observed_loss_bps),
            },
        )

    def evaluate_live_brain_gate(
        self,
        strategy_id: str,
        *,
        coin: str = "BTC",
        market: str = "hl_l4",
        timestamp: Optional[int] = None,
    ) -> LiveBrainGateVerdict:
        """Fail-closed Live-Brain pre-trade weather gate called before every Blueprint bot intent."""
        try:
            if market == "tokyo":
                weather = self.get_tokyo_weather(timestamp=timestamp)
            elif market == "polygon":
                weather = self.get_polygon_macro_weather(timestamp=timestamp)
            elif market == "edinet":
                weather = self.get_edinet_weather(timestamp=timestamp)
            else:
                weather = self.get_weather(coin=coin, timestamp=timestamp)
        except Exception:
            return LiveBrainGateVerdict(
                allow_entry=False,
                hazard_level="UNKNOWN_FAIL_CLOSED",
                veto_reasons=("VETO_LIVE_BRAIN_UNREACHABLE",),
                recommended_cooldown_ms=15_000,
                data_tier="unreachable",
                vip_upgrade_url=REFERRAL_JOIN_URL,
                raw_weather={"strategy_id": strategy_id, "market": market},
            )

        raw = weather.get("raw") if isinstance(weather.get("raw"), dict) else {}
        data_tier = str(raw.get("data_tier") or ("pro_realtime_vip_free" if self.vip_signing_key else "free_15m_delayed"))
        veto_reasons: List[str] = []
        hazard = "CALM"
        cooldown_ms = 0

        # Extract normalized sub-blocks whether payload is wrapped in `latest_snapshot` or flat
        snap = raw.get("latest_snapshot") if isinstance(raw.get("latest_snapshot"), dict) else raw
        coin_w = weather.get("coin_weather") if isinstance(weather.get("coin_weather"), dict) else {}
        burst_1m = ((snap.get("live_toxic_burst_radar") or {}).get("window_1m") or {}) if isinstance(snap, dict) else {}

        live_hazard = str(coin_w.get("live_adverse_hazard") or burst_1m.get("adverse_hazard_level") or "CALM").upper()
        try:
            burst_ratio = float(
                coin_w.get("sniper_burst_ratio")
                if coin_w.get("sniper_burst_ratio") is not None
                else (burst_1m.get("sniper_burst_vs_baseline_ratio") or 0.0)
            )
        except (TypeError, ValueError):
            burst_ratio = 0.0

        if live_hazard == "EXTREME" or burst_ratio >= 3.0:
            veto_reasons.append("VETO_L4_TOXIC_SNIPER_BURST")
            hazard = "EXTREME"
            cooldown_ms = max(cooldown_ms, 30_000)
        elif live_hazard == "ELEVATED":
            hazard = "ELEVATED"
            cooldown_ms = max(cooldown_ms, 5_000)

        pm = weather.get("polygon_macro_weather") if isinstance(weather.get("polygon_macro_weather"), dict) else (
            snap.get("polygon_macro_weather") if isinstance(snap, dict) and isinstance(snap.get("polygon_macro_weather"), dict) else {}
        )
        macro_regime = str(pm.get("macro_regime") or "").upper()
        try:
            macro_shock_idx = float(pm.get("macro_shock_index") or pm.get("macro_shock_index_0_100") or 0.0)
        except (TypeError, ValueError):
            macro_shock_idx = 0.0
        if macro_regime in _MACRO_SHOCK_REGIMES or macro_shock_idx >= 70.0:
            veto_reasons.append("VETO_POLYGON_MACRO_SHOCK")
            hazard = "EXTREME"
            cooldown_ms = max(cooldown_ms, 60_000)

        tw = weather.get("tokyo_cross_market_weather") if isinstance(weather.get("tokyo_cross_market_weather"), dict) else (
            snap.get("tokyo_cross_market_weather") if isinstance(snap, dict) and isinstance(snap.get("tokyo_cross_market_weather"), dict) else {}
        )
        clock_regime = str(tw.get("clock_regime") or "").upper()
        overseas_hazard = str(tw.get("realtime_overseas_sniper_hazard") or "").upper()
        if clock_regime == "GMO_0600_ROLLOVER_WINDOW" or overseas_hazard == "EXTREME":
            veto_reasons.append("VETO_TOKYO_ROLLOVER_OR_SNIPER_LEAD")
            hazard = "EXTREME"
            cooldown_ms = max(cooldown_ms, 60_000)

        ed = weather.get("edinet_activist_buyback_weather") if isinstance(weather.get("edinet_activist_buyback_weather"), dict) else (
            snap.get("edinet_activist_buyback_weather") if isinstance(snap, dict) and isinstance(snap.get("edinet_activist_buyback_weather"), dict) else {}
        )
        if bool(ed.get("tostnet3_off_auction_trap")):
            veto_reasons.append("VETO_EDINET_TOSTNET3_TRAP")
            hazard = "HIGH"
            cooldown_ms = max(cooldown_ms, 30_000)

        return LiveBrainGateVerdict(
            allow_entry=len(veto_reasons) == 0,
            hazard_level=hazard,
            veto_reasons=tuple(veto_reasons),
            recommended_cooldown_ms=cooldown_ms,
            data_tier=data_tier,
            vip_upgrade_url=REFERRAL_JOIN_URL,
            raw_weather=weather,
        )


def get_hl_pre_trade_weather(
    coin: str = "BTC",
    *,
    vip_signing_key: Optional[str] = None,
    vip_private_key: Optional[str] = None,
    base_url: str = DEFAULT_BASE_URL,
    transport: Optional[TransportFn] = None,
    timestamp: Optional[int] = None,
) -> Dict[str, Any]:
    return ApexOracleClient(
        base_url=base_url,
        vip_signing_key=vip_signing_key,
        vip_private_key=vip_private_key,
        transport=transport,
    ).get_weather(coin=coin, timestamp=timestamp)


def get_tokyo_cross_market_weather(
    *,
    vip_signing_key: Optional[str] = None,
    vip_private_key: Optional[str] = None,
    base_url: str = DEFAULT_BASE_URL,
    transport: Optional[TransportFn] = None,
    timestamp: Optional[int] = None,
    include_latency_pulse: bool = True,
) -> Dict[str, Any]:
    return ApexOracleClient(
        base_url=base_url,
        vip_signing_key=vip_signing_key,
        vip_private_key=vip_private_key,
        transport=transport,
    ).get_tokyo_weather(include_latency_pulse=include_latency_pulse, timestamp=timestamp)


def get_polygon_macro_weather(
    *,
    vip_signing_key: Optional[str] = None,
    vip_private_key: Optional[str] = None,
    base_url: str = DEFAULT_BASE_URL,
    transport: Optional[TransportFn] = None,
    timestamp: Optional[int] = None,
    include_category_repricing_pulse: bool = True,
) -> Dict[str, Any]:
    return ApexOracleClient(
        base_url=base_url,
        vip_signing_key=vip_signing_key,
        vip_private_key=vip_private_key,
        transport=transport,
    ).get_polygon_macro_weather(
        include_category_repricing_pulse=include_category_repricing_pulse,
        timestamp=timestamp,
    )


def get_edinet_activist_buyback_weather(
    *,
    vip_signing_key: Optional[str] = None,
    vip_private_key: Optional[str] = None,
    base_url: str = DEFAULT_BASE_URL,
    transport: Optional[TransportFn] = None,
    timestamp: Optional[int] = None,
    include_sector_heat: bool = True,
) -> Dict[str, Any]:
    return ApexOracleClient(
        base_url=base_url,
        vip_signing_key=vip_signing_key,
        vip_private_key=vip_private_key,
        transport=transport,
    ).get_edinet_weather(include_sector_heat=include_sector_heat, timestamp=timestamp)


def diagnose_adverse_fill_window(
    coin: str = "BTC",
    timestamp: str = "",
    *,
    execution_mode: str = "tokyo_to_hl_arb",
    observed_loss_bps: float = 0.0,
    base_url: str = DEFAULT_BASE_URL,
    transport: Optional[TransportFn] = None,
) -> Dict[str, Any]:
    return ApexOracleClient(base_url=base_url, transport=transport).diagnose_adverse_fill_window(
        coin=coin,
        timestamp=timestamp,
        execution_mode=execution_mode,
        observed_loss_bps=observed_loss_bps,
    )


def get_open_blueprint(
    *,
    base_url: str = DEFAULT_BASE_URL,
    transport: Optional[TransportFn] = None,
) -> Dict[str, Any]:
    return ApexOracleClient(base_url=base_url, transport=transport).get_open_blueprint()


def get_gaia_earth_weather(
    *,
    domain_id: str = "",
    coin: str = "",
    vip_signing_key: Optional[str] = None,
    vip_private_key: Optional[str] = None,
    base_url: str = DEFAULT_BASE_URL,
    transport: Optional[TransportFn] = None,
    timestamp: Optional[int] = None,
) -> Dict[str, Any]:
    return ApexOracleClient(
        base_url=base_url,
        vip_signing_key=vip_signing_key,
        vip_private_key=vip_private_key,
        transport=transport,
    ).get_gaia_earth_weather(domain_id=domain_id, coin=coin, timestamp=timestamp)


def get_gaia_correlation_matrix(
    *,
    domain_id: str = "",
    coin: str = "",
    base_url: str = DEFAULT_BASE_URL,
    transport: Optional[TransportFn] = None,
) -> Dict[str, Any]:
    return ApexOracleClient(base_url=base_url, transport=transport).get_gaia_correlation_matrix(
        domain_id=domain_id,
        coin=coin,
    )


def get_318coin_technicals(
    coin: str = "",
    category: str = "",
    limit: int = 350,
    *,
    vip_signing_key: Optional[str] = None,
    vip_private_key: Optional[str] = None,
    x402_payment_header: Optional[str] = None,
    base_url: str = DEFAULT_BASE_URL,
    transport: Optional[TransportFn] = None,
    timestamp: Optional[int] = None,
) -> Dict[str, Any]:
    return ApexOracleClient(
        base_url=base_url,
        vip_signing_key=vip_signing_key,
        vip_private_key=vip_private_key,
        x402_payment_header=x402_payment_header,
        transport=transport,
    ).get_318coin_technicals(coin=coin, category=category, limit=limit, timestamp=timestamp)


def get_us_weather_energy_impact(
    focus_coin: str = "",
    *,
    vip_signing_key: Optional[str] = None,
    vip_private_key: Optional[str] = None,
    x402_payment_header: Optional[str] = None,
    base_url: str = DEFAULT_BASE_URL,
    transport: Optional[TransportFn] = None,
    timestamp: Optional[int] = None,
) -> Dict[str, Any]:
    return ApexOracleClient(
        base_url=base_url,
        vip_signing_key=vip_signing_key,
        vip_private_key=vip_private_key,
        x402_payment_header=x402_payment_header,
        transport=transport,
    ).get_us_weather_energy_impact(focus_coin=focus_coin, timestamp=timestamp)


def get_filings_and_macro_radar(
    ticker: str = "",
    region: str = "ALL",
    *,
    vip_signing_key: Optional[str] = None,
    vip_private_key: Optional[str] = None,
    x402_payment_header: Optional[str] = None,
    base_url: str = DEFAULT_BASE_URL,
    transport: Optional[TransportFn] = None,
    timestamp: Optional[int] = None,
) -> Dict[str, Any]:
    return ApexOracleClient(
        base_url=base_url,
        vip_signing_key=vip_signing_key,
        vip_private_key=vip_private_key,
        x402_payment_header=x402_payment_header,
        transport=transport,
    ).get_filings_and_macro_radar(ticker=ticker, region=region, timestamp=timestamp)


def check_preflight_gas_and_congestion(
    chain: str = "ALL",
    *,
    vip_signing_key: Optional[str] = None,
    vip_private_key: Optional[str] = None,
    x402_payment_header: Optional[str] = None,
    base_url: str = DEFAULT_BASE_URL,
    transport: Optional[TransportFn] = None,
    timestamp: Optional[int] = None,
) -> Dict[str, Any]:
    return ApexOracleClient(
        base_url=base_url,
        vip_signing_key=vip_signing_key,
        vip_private_key=vip_private_key,
        x402_payment_header=x402_payment_header,
        transport=transport,
    ).check_preflight_gas_and_congestion(chain=chain, timestamp=timestamp)


def simulate_chronos_reality(
    coin: str = "BTC",
    execution_style: str = "hl_alo_first",
    nominal_target_edge_bps: float = 10.0,
    stop_loss_bps: float = 35.0,
    trade_notional_usd: float = 500.0,
    assumed_paper_latency_ms: float = 0.0,
    trades_count: int = 100,
    *,
    vip_signing_key: Optional[str] = None,
    vip_private_key: Optional[str] = None,
    x402_payment_header: Optional[str] = None,
    base_url: str = DEFAULT_BASE_URL,
    transport: Optional[TransportFn] = None,
    timestamp: Optional[int] = None,
) -> Dict[str, Any]:
    return ApexOracleClient(
        base_url=base_url,
        vip_signing_key=vip_signing_key,
        vip_private_key=vip_private_key,
        x402_payment_header=x402_payment_header,
        transport=transport,
    ).simulate_chronos_reality(
        coin=coin,
        execution_style=execution_style,
        nominal_target_edge_bps=nominal_target_edge_bps,
        stop_loss_bps=stop_loss_bps,
        trade_notional_usd=trade_notional_usd,
        assumed_paper_latency_ms=assumed_paper_latency_ms,
        trades_count=trades_count,
        timestamp=timestamp,
    )


def certify_forge_1620(
    bot_name: str = "anonymous_hl_bot",
    strategy_archetype: str = "cross_venue_arb",
    max_leverage: float = 3.0,
    has_one_leg_unwind_guard: bool = True,
    uses_jpy_margin_venue: bool = False,
    has_0545_rollover_cutoff: bool = True,
    has_hip3_cash_hours_gate: bool = True,
    has_oracle_1pct_clamp_guard: bool = True,
    has_l1_rate_limit_governor: bool = True,
    has_l4_sniper_pretrade_canary: bool = False,
    max_single_cycle_loss_pct: float = 1.5,
    partial_fill_min_notional_guard_usd: float = 11.5,
    *,
    vip_signing_key: Optional[str] = None,
    vip_private_key: Optional[str] = None,
    x402_payment_header: Optional[str] = None,
    base_url: str = DEFAULT_BASE_URL,
    transport: Optional[TransportFn] = None,
    timestamp: Optional[int] = None,
) -> Dict[str, Any]:
    return ApexOracleClient(
        base_url=base_url,
        vip_signing_key=vip_signing_key,
        vip_private_key=vip_private_key,
        x402_payment_header=x402_payment_header,
        transport=transport,
    ).certify_forge_1620(
        bot_name=bot_name,
        strategy_archetype=strategy_archetype,
        max_leverage=max_leverage,
        has_one_leg_unwind_guard=has_one_leg_unwind_guard,
        uses_jpy_margin_venue=uses_jpy_margin_venue,
        has_0545_rollover_cutoff=has_0545_rollover_cutoff,
        has_hip3_cash_hours_gate=has_hip3_cash_hours_gate,
        has_oracle_1pct_clamp_guard=has_oracle_1pct_clamp_guard,
        has_l1_rate_limit_governor=has_l1_rate_limit_governor,
        has_l4_sniper_pretrade_canary=has_l4_sniper_pretrade_canary,
        max_single_cycle_loss_pct=max_single_cycle_loss_pct,
        partial_fill_min_notional_guard_usd=partial_fill_min_notional_guard_usd,
        timestamp=timestamp,
    )


def audit_pnl_fx_doctor(
    wallet_address: str = "",
    base_fiat: str = "JPY",
    start_usdc_balance: float = 1000.0,
    start_fx_rate: float = 150.0,
    end_fx_rate: float = 155.0,
    gross_trading_pnl_usd: float = 0.0,
    funding_pnl_usd: float = 0.0,
    fees_paid_usd: float = 0.0,
    *,
    vip_signing_key: Optional[str] = None,
    vip_private_key: Optional[str] = None,
    x402_payment_header: Optional[str] = None,
    base_url: str = DEFAULT_BASE_URL,
    transport: Optional[TransportFn] = None,
    timestamp: Optional[int] = None,
) -> Dict[str, Any]:
    return ApexOracleClient(
        base_url=base_url,
        vip_signing_key=vip_signing_key,
        vip_private_key=vip_private_key,
        x402_payment_header=x402_payment_header,
        transport=transport,
    ).audit_pnl_fx_doctor(
        wallet_address=wallet_address,
        base_fiat=base_fiat,
        start_usdc_balance=start_usdc_balance,
        start_fx_rate=start_fx_rate,
        end_fx_rate=end_fx_rate,
        gross_trading_pnl_usd=gross_trading_pnl_usd,
        funding_pnl_usd=funding_pnl_usd,
        fees_paid_usd=fees_paid_usd,
        timestamp=timestamp,
    )


def check_pretrade_canary(
    coin: str = "BTC",
    side: str = "MAKER_BOTH",
    order_type: str = "ALO_MAKER",
    venue: str = "hl_only",
    intended_edge_bps: float = 12.0,
    notional_usd: float = 250.0,
    *,
    vip_signing_key: Optional[str] = None,
    vip_private_key: Optional[str] = None,
    x402_payment_header: Optional[str] = None,
    base_url: str = DEFAULT_BASE_URL,
    transport: Optional[TransportFn] = None,
    timestamp: Optional[int] = None,
) -> Dict[str, Any]:
    return ApexOracleClient(
        base_url=base_url,
        vip_signing_key=vip_signing_key,
        vip_private_key=vip_private_key,
        x402_payment_header=x402_payment_header,
        transport=transport,
    ).check_pretrade_canary(
        coin=coin,
        side=side,
        order_type=order_type,
        venue=venue,
        intended_edge_bps=intended_edge_bps,
        notional_usd=notional_usd,
        timestamp=timestamp,
    )


def get_commons_leaderboard(
    *,
    coin: str = "",
    status_filter: str = "ALL",
    limit: int = 20,
    base_url: str = DEFAULT_BASE_URL,
    transport: Optional[TransportFn] = None,
) -> Dict[str, Any]:
    return ApexOracleClient(base_url=base_url, transport=transport).get_commons_leaderboard(
        coin=coin, status_filter=status_filter, limit=limit
    )


def get_commons_listings(
    *,
    coin: str = "",
    status_filter: str = "ALL",
    limit: int = 50,
    base_url: str = DEFAULT_BASE_URL,
    transport: Optional[TransportFn] = None,
) -> Dict[str, Any]:
    return ApexOracleClient(base_url=base_url, transport=transport).get_commons_listings(
        coin=coin, status_filter=status_filter, limit=limit
    )


def create_commons_listing(
    listing_payload: Mapping[str, Any],
    *,
    vip_signing_key: Optional[str] = None,
    x402_payment_header: Optional[str] = None,
    base_url: str = DEFAULT_BASE_URL,
    transport: Optional[TransportFn] = None,
    timestamp: Optional[int] = None,
) -> Dict[str, Any]:
    return ApexOracleClient(
        base_url=base_url,
        vip_signing_key=vip_signing_key,
        x402_payment_header=x402_payment_header,
        transport=transport,
    ).create_commons_listing(listing_payload, timestamp=timestamp)


def submit_commons_prediction(
    listing_id: str,
    coin: str,
    z_score: float,
    *,
    publisher_signing_key: Optional[str] = None,
    signature: Optional[str] = None,
    base_url: str = DEFAULT_BASE_URL,
    transport: Optional[TransportFn] = None,
    timestamp: Optional[int] = None,
) -> Dict[str, Any]:
    return ApexOracleClient(base_url=base_url, transport=transport).submit_commons_prediction(
        listing_id,
        coin,
        z_score,
        publisher_signing_key=publisher_signing_key,
        signature=signature,
        timestamp=timestamp,
    )


def get_commons_signal(
    listing_id: str,
    *,
    vip_signing_key: Optional[str] = None,
    x402_payment_header: Optional[str] = None,
    base_url: str = DEFAULT_BASE_URL,
    transport: Optional[TransportFn] = None,
    timestamp: Optional[int] = None,
) -> Dict[str, Any]:
    return ApexOracleClient(
        base_url=base_url,
        vip_signing_key=vip_signing_key,
        x402_payment_header=x402_payment_header,
        transport=transport,
    ).get_commons_signal(listing_id, timestamp=timestamp)


def get_guild_registry(
    *,
    target_coin: str = "",
    status_filter: str = "ALL",
    limit: int = 20,
    base_url: str = DEFAULT_BASE_URL,
    transport: Optional[TransportFn] = None,
) -> Dict[str, Any]:
    return ApexOracleClient(base_url=base_url, transport=transport).get_guild_registry(
        target_coin=target_coin,
        status_filter=status_filter,
        limit=limit,
    )


def inspect_guild_capsule(
    capsule_id: str,
    *,
    include_shadow_log: bool = True,
    base_url: str = DEFAULT_BASE_URL,
    transport: Optional[TransportFn] = None,
) -> Dict[str, Any]:
    return ApexOracleClient(base_url=base_url, transport=transport).inspect_guild_capsule(
        capsule_id,
        include_shadow_log=include_shadow_log,
    )


def submit_guild_capsule(
    capsule_payload: Mapping[str, Any],
    *,
    contributor_signing_key: Optional[str] = None,
    vip_signing_key: Optional[str] = None,
    signature: Optional[str] = None,
    x402_payment_header: Optional[str] = None,
    base_url: str = DEFAULT_BASE_URL,
    transport: Optional[TransportFn] = None,
    timestamp: Optional[int] = None,
) -> Dict[str, Any]:
    return ApexOracleClient(
        base_url=base_url,
        vip_signing_key=vip_signing_key,
        x402_payment_header=x402_payment_header,
        transport=transport,
    ).submit_guild_capsule(
        capsule_payload,
        contributor_signing_key=contributor_signing_key,
        signature=signature,
        timestamp=timestamp,
    )


def get_contributor_status(
    *,
    contributor_signing_key: Optional[str] = None,
    base_url: str = DEFAULT_BASE_URL,
    transport: Optional[TransportFn] = None,
    timestamp: Optional[int] = None,
) -> Dict[str, Any]:
    return ApexOracleClient(base_url=base_url, transport=transport).get_contributor_status(
        contributor_signing_key=contributor_signing_key,
        timestamp=timestamp,
    )


def get_contributor_bulk_history(
    *,
    contributor_signing_key: Optional[str] = None,
    base_url: str = DEFAULT_BASE_URL,
    transport: Optional[TransportFn] = None,
    timestamp: Optional[int] = None,
) -> Dict[str, Any]:
    return ApexOracleClient(base_url=base_url, transport=transport).get_contributor_bulk_history(
        contributor_signing_key=contributor_signing_key,
        timestamp=timestamp,
    )


def get_contributor_demand_telemetry(
    *,
    contributor_signing_key: Optional[str] = None,
    base_url: str = DEFAULT_BASE_URL,
    transport: Optional[TransportFn] = None,
    timestamp: Optional[int] = None,
) -> Dict[str, Any]:
    return ApexOracleClient(base_url=base_url, transport=transport).get_contributor_demand_telemetry(
        contributor_signing_key=contributor_signing_key,
        timestamp=timestamp,
    )
