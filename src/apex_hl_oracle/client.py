"""APEX Headless Oracle — Zero-Dependency Client & Fail-Closed Live-Brain Gate.

Strictly descriptive market-structure software provided AS-IS under MIT License
(investment_advice: False, trading_signal: False, profit_guarantee: False).
"""

from __future__ import annotations

from dataclasses import dataclass
import json
import time
from typing import Any, Callable, Dict, List, Mapping, Optional, Tuple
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
