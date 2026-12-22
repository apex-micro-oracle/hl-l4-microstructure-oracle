"""APEX Hyperliquid L4 Microstructure Oracle — Stdlib-First 1-Line Python Client.

Strictly descriptive on-chain microstructure statistics (`investment_advice: False`, `trading_signal: False`).
Optional permanent 0 USDC Pro Realtime VIP Pass (+ 4% Hyperliquid protocol fee discount on first $25M volume):
    https://app.hyperliquid.xyz/join/APEXORACLE  (code: APEXORACLE, min $100 HL cumVlm)
"""

from __future__ import annotations

import json
import time
from typing import Any, Callable, Dict, Mapping, Optional
import urllib.request

DEFAULT_BASE_URL = "https://apex-headless-oracle.apex-micro-oracle.workers.dev"
REFERRAL_JOIN_URL = "https://app.hyperliquid.xyz/join/APEXORACLE"

TransportFn = Callable[[str, Mapping[str, str]], Dict[str, Any]]


def _default_transport(url: str, headers: Mapping[str, str], body_bytes: Optional[bytes] = None) -> Dict[str, Any]:
    method = "POST" if body_bytes is not None else "GET"
    req = urllib.request.Request(url, data=body_bytes, headers=dict(headers), method=method)
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode("utf-8"))


# Pure-stdlib Keccak-256 & secp256k1 fallback (base-10 decimal curve constants, zero 64-hex literals)
_KECCAK_MASK64 = 18446744073709551615
_KECCAK_RATE_BYTES = 136
_KECCAK_RC = (
    1, 32898, 9223372036854808714, 9223372039002292224,
    32907, 2147483649, 9223372039002292353, 9223372036854808585,
    138, 136, 2147516425, 2147483658,
    2147516555, 9223372036854775947, 9223372036854808713, 9223372036854808579,
    9223372036854808578, 9223372036854775936, 32778, 9223372039002259466,
    9223372039002292353, 9223372036854808704, 2147483649, 9223372039002292232,
)
_KECCAK_ROT = (0, 1, 62, 28, 27, 36, 44, 6, 55, 20, 3, 10, 43, 25, 39, 41, 45, 15, 21, 8, 18, 2, 61, 56, 14)
_KECCAK_PI = (0, 10, 20, 5, 15, 16, 1, 11, 21, 6, 7, 17, 2, 12, 22, 23, 8, 18, 3, 13, 14, 24, 9, 19, 4)
_SECP_P = 115792089237316195423570985008687907853269984665640564039457584007908834671663
_SECP_N = 115792089237316195423570985008687907852837564279074904382605163141518161494337
_SECP_HALF_N = _SECP_N // 2
_SECP_G = (
    55066263022277343669578718895168534326250603453777594175500187360389116729240,
    32670510020758816978083085130507043184471273380659243275938904335757337482424,
)


def _rotl64(x: int, n: int) -> int:
    return (x & _KECCAK_MASK64) if n == 0 else (((x << n) | (x >> (64 - n))) & _KECCAK_MASK64)


def _keccak256(data: bytes) -> bytes:
    buf = bytearray(data)
    buf.append(1)
    while len(buf) % _KECCAK_RATE_BYTES != 0:
        buf.append(0)
    buf[-1] |= 128
    state = [0] * 25
    for off in range(0, len(buf), _KECCAK_RATE_BYTES):
        blk = buf[off : off + _KECCAK_RATE_BYTES]
        for i in range(17):
            state[i] ^= int.from_bytes(blk[i * 8 : i * 8 + 8], "little")
        for r in range(24):
            c = [state[x] ^ state[x + 5] ^ state[x + 10] ^ state[x + 15] ^ state[x + 20] for x in range(5)]
            d = [c[(x + 4) % 5] ^ _rotl64(c[(x + 1) % 5], 1) for x in range(5)]
            for y in range(0, 25, 5):
                for x in range(5):
                    state[y + x] ^= d[x]
            b = [0] * 25
            for i in range(25):
                b[_KECCAK_PI[i]] = _rotl64(state[i], _KECCAK_ROT[i])
            for y in range(0, 25, 5):
                t0, t1, t2, t3, t4 = b[y : y + 5]
                state[y : y + 5] = [
                    t0 ^ ((~t1 & _KECCAK_MASK64) & t2),
                    t1 ^ ((~t2 & _KECCAK_MASK64) & t3),
                    t2 ^ ((~t3 & _KECCAK_MASK64) & t4),
                    t3 ^ ((~t4 & _KECCAK_MASK64) & t0),
                    t4 ^ ((~t0 & _KECCAK_MASK64) & t1),
                ]
            state[0] ^= _KECCAK_RC[r]
    out = bytearray()
    for i in range(4):
        out.extend(state[i].to_bytes(8, "little"))
    return bytes(out)


def _secp_add(p1, p2):
    if p1 is None:
        return p2
    if p2 is None:
        return p1
    x1, y1 = p1
    x2, y2 = p2
    if x1 == x2:
        if (y1 + y2) % _SECP_P == 0:
            return None
        lam = (3 * x1 * x1 * pow(2 * y1, -1, _SECP_P)) % _SECP_P
    else:
        lam = ((y2 - y1) * pow((x2 - x1) % _SECP_P, -1, _SECP_P)) % _SECP_P
    x3 = (lam * lam - x1 - x2) % _SECP_P
    return (x3, (lam * (x1 - x3) - y1) % _SECP_P)


def _secp_mul(pt, scalar: int):
    res, add, k = None, pt, scalar % _SECP_N
    while k > 0:
        if k & 1:
            res = _secp_add(res, add)
        add = _secp_add(add, add)
        k >>= 1
    return res


def _pure_stdlib_personal_sign(signing_key_hex: str, message: str):
    import hashlib
    import hmac

    raw = str(signing_key_hex).strip()
    raw = raw[2:] if raw.lower().startswith("0x") else raw
    d = int(raw, 16)
    pub = _secp_mul(_SECP_G, d)
    addr_hex = _keccak256(pub[0].to_bytes(32, "big") + pub[1].to_bytes(32, "big"))[-20:].hex()
    dig = _keccak256(addr_hex.encode("ascii")).hex()
    checksum_addr = "0x" + "".join(
        ch.upper() if (ch in "abcdef" and int(dig[i], 16) >= 8) else ch for i, ch in enumerate(addr_hex)
    )
    mb = message.encode("utf-8")
    z = int.from_bytes(_keccak256(f"\x19Ethereum Signed Message:\n{len(mb)}".encode("utf-8") + mb), "big") % _SECP_N
    xo, ho = d.to_bytes(32, "big"), z.to_bytes(32, "big")
    v, km = b"\x01" * 32, b"\x00" * 32
    km = hmac.new(km, v + b"\x00" + xo + ho, hashlib.sha256).digest()
    v = hmac.new(km, v, hashlib.sha256).digest()
    km = hmac.new(km, v + b"\x01" + xo + ho, hashlib.sha256).digest()
    v = hmac.new(km, v, hashlib.sha256).digest()
    while True:
        v = hmac.new(km, v, hashlib.sha256).digest()
        k = int.from_bytes(v, "big")
        if 0 < k < _SECP_N:
            pt = _secp_mul(_SECP_G, k)
            if pt is not None:
                rx, ry = pt
                r = rx % _SECP_N
                if r != 0:
                    rec = (ry & 1) | (2 if rx >= _SECP_N else 0)
                    s = (pow(k, -1, _SECP_N) * (z + r * d)) % _SECP_N
                    if s != 0:
                        if s > _SECP_HALF_N:
                            s = _SECP_N - s
                            rec ^= 1
                        return checksum_addr, "0x" + (r.to_bytes(32, "big") + s.to_bytes(32, "big") + bytes([27 + rec])).hex()


def build_vip_headers(
    vip_private_key: Optional[str] = None,
    *,
    vip_signing_key: Optional[str] = None,
    resource_path: str = "/api/v1/pro/realtime-bundle",
    timestamp: Optional[int] = None,
) -> Dict[str, str]:
    """Build gasless EIP-191 VIP Pass headers (pure-stdlib fallback when `eth_account` is absent)."""
    key = vip_signing_key if vip_signing_key is not None else vip_private_key
    if not key:
        raise ValueError("vip_signing_key is required")
    ts = int(timestamp) if timestamp is not None else int(time.time())
    try:
        from eth_account import Account
        from eth_account.messages import encode_defunct

        acct = Account.from_key(key)
        msg = (
            f"APEX-VIP-PASS-V1\n"
            f"address:{acct.address.lower()}\n"
            f"timestamp:{ts}\n"
            f"resource:{resource_path.strip()}"
        )
        sig = Account.sign_message(encode_defunct(text=msg), acct.key).signature.hex()
        if not sig.startswith("0x"):
            sig = "0x" + sig
        addr = acct.address
    except ImportError:
        addr_tmp, _ = _pure_stdlib_personal_sign(key, "init")
        msg = (
            f"APEX-VIP-PASS-V1\n"
            f"address:{addr_tmp.lower()}\n"
            f"timestamp:{ts}\n"
            f"resource:{resource_path.strip()}"
        )
        addr, sig = _pure_stdlib_personal_sign(key, msg)
    return {
        "X-APEX-VIP-ADDRESS": addr,
        "X-APEX-VIP-TIMESTAMP": str(ts),
        "X-APEX-VIP-SIGNATURE": sig,
    }


class ApexOracleClient:
    """Read-only client for the APEX Hyperliquid L4 Microstructure & Bot Crowding Oracle."""

    def __init__(
        self,
        base_url: str = DEFAULT_BASE_URL,
        *,
        vip_private_key: Optional[str] = None,
        transport: Optional[TransportFn] = None,
    ) -> None:
        self.base_url = str(base_url or DEFAULT_BASE_URL).rstrip("/")
        self.vip_private_key = vip_private_key
        self._transport = transport or _default_transport

    def get_weather(
        self,
        coin: str = "BTC",
        *,
        pro_realtime: Optional[bool] = None,
        timestamp: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Fetch neutral microstructure weather (and optional coin filter)."""
        use_pro = bool(self.vip_private_key) if pro_realtime is None else bool(pro_realtime)
        path = "/api/v1/pro/realtime-bundle" if use_pro else "/api/v1/public/weather"
        headers: Dict[str, str] = {"Accept": "application/json"}
        if self.vip_private_key:
            headers.update(
                build_vip_headers(
                    self.vip_private_key,
                    resource_path=path,
                    timestamp=timestamp,
                )
            )
        raw = self._transport(f"{self.base_url}{path}", headers)
        snap = raw.get("latest_snapshot") if isinstance(raw.get("latest_snapshot"), dict) else raw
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


def get_hl_pre_trade_weather(
    coin: str = "BTC",
    *,
    vip_private_key: Optional[str] = None,
    base_url: str = DEFAULT_BASE_URL,
    transport: Optional[TransportFn] = None,
    timestamp: Optional[int] = None,
) -> Dict[str, Any]:
    """1-line helper returning strictly descriptive Hyperliquid L4 microstructure weather."""
    client = ApexOracleClient(
        base_url=base_url,
        vip_private_key=vip_private_key,
        transport=transport,
    )
    return client.get_weather(coin=coin, timestamp=timestamp)


def sign_all_access_vip_headers(
    vip_private_key: str,
    *,
    timestamp: Optional[int] = None,
) -> Dict[str, str]:
    """Build a single wildcard All-Access EIP-191 VIP Pass signature (`resource:/api/v1/pro/*`)."""
    return build_vip_headers(
        vip_private_key,
        resource_path="/api/v1/pro/*",
        timestamp=timestamp,
    )


def get_tokyo_cross_market_weather(
    *,
    vip_private_key: Optional[str] = None,
    base_url: str = DEFAULT_BASE_URL,
    transport: Optional[TransportFn] = None,
    timestamp: Optional[int] = None,
    include_latency_pulse: bool = True,
) -> Dict[str, Any]:
    """1-line helper returning proprietary aggregated Tokyo Cross-Market & Latency Weather."""
    root = str(base_url or DEFAULT_BASE_URL).rstrip("/")
    path = "/api/v1/pro/tokyo-weather" if vip_private_key else "/api/v1/public/weather"
    headers: Dict[str, str] = {"Accept": "application/json"}
    if vip_private_key:
        headers.update(build_vip_headers(vip_private_key, resource_path=path, timestamp=timestamp))
    tx = transport or _default_transport
    raw = tx(f"{root}{path}", headers)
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


def get_polygon_macro_weather(
    *,
    vip_private_key: Optional[str] = None,
    base_url: str = DEFAULT_BASE_URL,
    transport: Optional[TransportFn] = None,
    timestamp: Optional[int] = None,
    include_category_repricing_pulse: bool = True,
) -> Dict[str, Any]:
    """1-line helper returning public Polygon prediction macro & weekend FX weather."""
    root = str(base_url or DEFAULT_BASE_URL).rstrip("/")
    path = "/api/v1/pro/polygon-macro-weather" if vip_private_key else "/api/v1/public/weather"
    headers: Dict[str, str] = {"Accept": "application/json"}
    if vip_private_key:
        headers.update(sign_all_access_vip_headers(vip_private_key, timestamp=timestamp))
    tx = transport or _default_transport
    raw = tx(f"{root}{path}", headers)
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


def get_edinet_activist_buyback_weather(
    *,
    vip_private_key: Optional[str] = None,
    base_url: str = DEFAULT_BASE_URL,
    transport: Optional[TransportFn] = None,
    timestamp: Optional[int] = None,
    include_sector_heat: bool = True,
) -> Dict[str, Any]:
    """1-line helper returning Japan FSA EDINET activist 5% & share buyback weather (PDL 1.0)."""
    root = str(base_url or DEFAULT_BASE_URL).rstrip("/")
    path = "/api/v1/pro/edinet-weather" if vip_private_key else "/api/v1/public/weather"
    headers: Dict[str, str] = {"Accept": "application/json"}
    if vip_private_key:
        headers.update(sign_all_access_vip_headers(vip_private_key, timestamp=timestamp))
    tx = transport or _default_transport
    raw = tx(f"{root}{path}", headers)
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


def diagnose_adverse_fill_window(
    coin: str = "BTC",
    timestamp: str = "",
    *,
    execution_mode: str = "tokyo_to_hl_arb",
    observed_loss_bps: float = 0.0,
    base_url: str = DEFAULT_BASE_URL,
    transport: Optional[TransportFn] = None,
) -> Dict[str, Any]:
    """1-line helper calling free Tool #8 `diagnose_adverse_fill_and_latency_window`."""
    root = str(base_url or DEFAULT_BASE_URL).rstrip("/")
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {
            "name": "diagnose_adverse_fill_and_latency_window",
            "arguments": {
                "coin": coin,
                "timestamp": timestamp,
                "execution_mode": execution_mode,
                "observed_loss_bps": float(observed_loss_bps),
            },
        },
    }
    body_bytes = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    headers = {"Accept": "application/json", "Content-Type": "application/json"}
    tx = transport or _default_transport
    return tx(f"{root}/mcp", headers, body_bytes)


def get_open_blueprint(
    *,
    base_url: str = DEFAULT_BASE_URL,
    transport: Optional[TransportFn] = None,
) -> Dict[str, Any]:
    """1-line helper fetching the Open-APEX 4-Market Blueprint JSON spec."""
    root = str(base_url or DEFAULT_BASE_URL).rstrip("/")
    tx = transport or _default_transport
    return tx(f"{root}/api/v1/public/open-blueprint", {"Accept": "application/json"})
