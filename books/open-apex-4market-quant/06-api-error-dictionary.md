---
title: "付録：実戦APIエラー逆引き辞典（6大罠と確定修正コード）"
free: true
---
# APEX API Error-String Reverse-Lookup Dictionary (EN / JA)

> 6 real-battle API traps across Hyperliquid `unifiedAccount`, HIP-3 `asset_id = 100000`, GMO Coin `ERR-5003` & `05:45 JST` rollover, Japan FSA EDINET `ToSTNeT-3`, TSE `T+2` zero-postal record dates, and Cloudflare `error code: 1010` / `730ms` L1 RTT.
> Strictly descriptive engineering reference under MIT License / AS-IS (`investment_advice: false`, `trading_signal: false`, `profit_guarantee: false`).

- **Live HTML (`FAQPage` JSON-LD)**: `https://apex-headless-oracle.apex-micro-oracle.workers.dev/error-dictionary`
- **Filterable JSON (`?q=` / `?code=`)**: `https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/error-dictionary`
- **Remote MCP (`streamable-http`, 21 tools)**: `https://apex-headless-oracle.apex-micro-oracle.workers.dev/mcp`
- **All-Access VIP Pass (0 USDC, +4% HL fee discount)**: https://app.hyperliquid.xyz/join/APEXORACLE (code `APEXORACLE`)

## Zero-Friction Python `urllib` Quickstart (Cloudflare `error code: 1010` Fix)

Cloudflare shared *.workers.dev blocks default Python-urllib/* User-Agent with HTTP 403 error code: 1010 before Worker execution. Always pass an explicit User-Agent header, use curl / pip install apex-hl-oracle, or fetch the bare-urllib-safe GitHub Raw mirrors.

```bash
python3 -c "import urllib.request; r=urllib.request.Request('https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/error-dictionary', headers={'User-Agent':'apex-hl-oracle/1.2'}); print(urllib.request.urlopen(r, timeout=10).read().decode()[:300])"
curl -sS 'https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/error-dictionary'
pip install apex-hl-oracle && apex-hl-oracle blueprint
```

Bare `Python-urllib`-compatible static GitHub Raw mirrors:
- `https://raw.githubusercontent.com/apex-micro-oracle/hl-l4-microstructure-oracle/main/llms.txt`
- `https://raw.githubusercontent.com/apex-micro-oracle/hl-l4-microstructure-oracle/main/llms-full.txt`
- `https://raw.githubusercontent.com/apex-micro-oracle/hl-l4-microstructure-oracle/main/ERROR_STRING_DICTIONARY.md`

## 1. `HL-UNIFIED-ACCOUNT-VALUE-ZERO` — Hyperliquid unifiedAccount shows clearinghouseState accountValue == "0.0" when flat

**日本語タイトル**: Hyperliquid unifiedAccount でフラット時に clearinghouseState.accountValue が 0.0 になる罠

- **Severity**: `HIGH` | **Category**: `hyperliquid_account_state`
- **Search Signatures**: `clearinghouseState` / `marginSummary.accountValue == "0.0"` / `withdrawable == "0.0"` / `userAbstraction: "unifiedAccount"` / `spotClearinghouseState` / `tokenToAvailableAfterMaintenance` / `USDC deposit shows $0 perp margin when flat`
- **Symptom (EN)**: Deposited USDC appears missing in clearinghouseState.marginSummary.accountValue ("0.0") and withdrawable ("0.0") whenever perp positions are flat, causing bots to falsely halt on insufficient margin.
- **症状 (JA)**: USDC を入金済みなのにノーポジ時に clearinghouseState.marginSummary.accountValue や withdrawable が "0.0" を返し、Bot が証拠金不足と誤判定して停止する現象。
- **Root Cause (EN)**: Under userAbstraction == "unifiedAccount", idle collateral lives in spotClearinghouseState (balances entry with coin == "USDC" and tokenToAvailableAfterMaintenance), while clearinghouseState.marginSummary.accountValue reflects 0.0 when no perpetual position is actively margined.
- **根本原因 (JA)**: userAbstraction == "unifiedAccount" 有効時は、未使用担保は spotClearinghouseState （balances の coin == "USDC" / tokenToAvailableAfterMaintenance）に置かれ、clearinghouseState.marginSummary.accountValue はノーポジ時に 0.0 を返します。
- **Deterministic Fix (EN)**: Query BOTH info types (userAbstraction + spotClearinghouseState + clearinghouseState) and compute effective margin from spot USDC available balance. Verify zero-custody visibility in 1 call via audit_pure_pnl_fx_illusion_and_sniper_damage (/api/v1/public/pnl-fx-doctor) using only a public placeholder or read-only balances.
- **解決策 (JA)**: userAbstraction・spotClearinghouseState・clearinghouseState の3種類を同時に取得し、spot 側 USDC 残高と tokenToAvailableAfterMaintenance を実証拠金として算出します。ゼロカストディの1コール診断は MCP ツール audit_pure_pnl_fx_illusion_and_sniper_damage （/api/v1/public/pnl-fx-doctor）で確認できます。
- **Related MCP Tools**: `audit_pure_pnl_fx_illusion_and_sniper_damage`
- **Endpoints**: `/api/v1/public/pnl-fx-doctor`, `/api/v1/pro/pnl-fx-doctor`

```python
import json, urllib.request
def hl_effective_usdc(user_addr="0xYOUR_PUBLIC_WALLET_ADDRESS"):
    def post(payload):
        req = urllib.request.Request(
            "https://api.hyperliquid.xyz/info",
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json", "User-Agent": "apex-hl-oracle/1.2"},
        )
        with urllib.request.urlopen(req, timeout=10) as r:
            return json.loads(r.read().decode())
    mode = post({"type": "userAbstraction", "user": user_addr})
    ch = post({"type": "clearinghouseState", "user": user_addr})
    spot = post({"type": "spotClearinghouseState", "user": user_addr})
    usdc = next((float(b["total"]) - float(b.get("hold", 0)) for b in spot.get("balances", []) if b.get("coin") == "USDC"), 0.0)
    return {"mode": mode, "perp_account_value": float(ch.get("marginSummary", {}).get("accountValue", 0.0)), "spot_usdc_free": usdc}
```

## 2. `HL-HIP3-ASSET-ID-100000` — HIP-3 builder-deployed perp Invalid asset / 100000 offset & ±1% oracle clamp

**日本語タイトル**: HIP-3 Builder-deployed perp の asset_id 100000 オフセット＆ ±1% オラクルクランプ

- **Severity**: `HIGH` | **Category**: `hyperliquid_hip3_builder_perps`
- **Search Signatures**: `HIP-3` / `Builder-deployed perp` / `xyz:NVDA` / `xyz:GOLD` / `xyz:NATGAS` / `Invalid asset` / `100000` / `Order price cannot be more than 1% away from oracle` / `onlyIsolated` / `perpDexs` / `metaAndAssetCtxs`
- **Symptom (EN)**: Orders on xyz:NVDA, xyz:GOLD, or xyz:NATGAS fail with Invalid asset, size precision errors, or 'Order price cannot be more than 1% away from oracle' during off-hours/earnings re-anchoring.
- **症状 (JA)**: xyz:NVDA・xyz:GOLD・xyz:NATGAS 等の HIP-3 銘柄への発注が Invalid asset や szDecimals 桁誤差、または ±1% オラクル乖離エラーで拒否される現象。
- **Root Cause (EN)**: Builder-deployed DEX perps use asset_id = 100000 + perp_dex_index * 10000 + index_in_dex_meta (for perpDexs[1] == "xyz", asset_id = 110000 + idx). Many HIP-3 markets are onlyIsolated, enforce strict szDecimals rounding, and apply ±1% per-block L1 oracle clamping during Monday open or earnings staircases.
- **根本原因 (JA)**: HIP-3 銘柄の資産IDは asset_id = 100000 + perp_dex_index * 10000 + index_in_dex_meta （perpDexs[1] == "xyz" の場合は 110000 + idx）で算出します。また onlyIsolated 制約や szDecimals 丸め、月曜寄り付き・決算時の1ブロック ±1% オラクルクランプが適用されます。
- **Deterministic Fix (EN)**: Fetch perpDexs and dex-scoped metaAndAssetCtxs dynamically instead of hardcoding indices, round prices to 5 significant figures & sizes to szDecimals, and pre-check clamp hazard with check_pretrade_canary_gatekeeper + get_318coin_server_technicals_and_funding (covers 318 markets: 178 Core + 140 HIP-3 xyz).
- **解決策 (JA)**: perpDexs と dex 指定の metaAndAssetCtxs を動的取得して asset_id を計算し、szDecimals 丸めと有効数字5桁の価格丸めを適用します。発注前のクランプ警戒は check_pretrade_canary_gatekeeper と get_318coin_server_technicals_and_funding （Core 178 + HIP-3 xyz 140 = 318銘柄）で事前判定できます。
- **Related MCP Tools**: `check_pretrade_canary_gatekeeper`, `get_318coin_server_technicals_and_funding`
- **Endpoints**: `/api/v1/public/pretrade-canary`, `/api/v1/public/technicals-318`

```python
def hip3_asset_id(perp_dex_index: int, index_in_dex_meta: int) -> int:
    # perpDexs[1] == 'xyz' -> 100000 + 1 * 10000 + idx = 110000 + idx
    return 100000 + (int(perp_dex_index) * 10000) + int(index_in_dex_meta)
```

## 3. `GMO-ERR-5003-AND-0545-ROLLOVER` — GMO Coin ERR-5003 rate-limit, EXPIRED_SOK & 05:45 JST rollover swap cutoff

**日本語タイトル**: GMOコイン ERR-5003 レート制限・EXPIRED_SOK・05:45 JST ロールオーバー遮断

- **Severity**: `HIGH` | **Category**: `tokyo_domestic_exchange_ops`
- **Search Signatures**: `ERR-5003` / `Requests are too many` / `ERR-5106` / `EXPIRED_SOK` / `timeInForce: "SOK"` / `ERR-5201` / `06:00 JST 0.04% rollover fee` / `14.6% APR`
- **Symptom (EN)**: High-frequency cancel/replace loops trigger ERR-5003 (Requests are too many), post-only orders return EXPIRED_SOK, and overnight leverage positions quietly pay 0.04%/day (14.6% APR) at 06:00 JST.
- **症状 (JA)**: 高速リクオートで ERR-5003 が多発し、Post-Only 注文が EXPIRED_SOK で失効するほか、06:00 JST を跨いだレバレッジ建玉に毎日 0.04%（年率 14.6%）のロールオーバー手数料が発生します。
- **Root Cause (EN)**: GMO Coin enforces strict per-second private API rate limits (ERR-5003), rejects crossing SOK (Post-Only) limit orders immediately (EXPIRED_SOK), and bills daily leverage maintenance fees at 06:00 JST plus scheduled Saturday maintenance windows.
- **根本原因 (JA)**: GMOコインはプライベートAPIの秒間レート制限（ERR-5003）と、板を叩く SOK（Post-Only）注文の即時失効（EXPIRED_SOK）、06:00 JST の日次レバレッジ手数料課金、土曜定期メンテを課します。
- **Deterministic Fix (EN)**: Enforce a 20 req/s token-bucket limiter with idempotent jittered backoff on ERR-5003, treat EXPIRED_SOK as non-fatal maker contention, and enforce Valve 5 mandatory 05:45 JST pre-rollover entry cutoff & flatten plus Saturday maintenance blackout. Audit clock cutoffs via check_pretrade_canary_gatekeeper and get_tokyo_cross_market_and_latency_weather.
- **解決策 (JA)**: 20 req/s のトークンバケットと ERR-5003 時のジッター付きリトライを実装し、EXPIRED_SOK は非致命の板競合として扱います。Valve 5 に従い 05:45 JST の新規遮断・建玉解消と土曜メンテ遮断をcheck_pretrade_canary_gatekeeper / get_tokyo_cross_market_and_latency_weather で徹底します。
- **Related MCP Tools**: `check_pretrade_canary_gatekeeper`, `get_tokyo_cross_market_and_latency_weather`
- **Endpoints**: `/api/v1/public/pretrade-canary`, `/api/v1/pro/tokyo-weather`

```python
import random, time
def gmo_backoff_delay(attempt: int) -> float:
    return min(2.0, (0.08 * (2 ** attempt)) + random.uniform(0.01, 0.05))
def is_gmo_rollover_blackout(jst_hhmm: int) -> bool:
    return 545 <= jst_hhmm <= 610
```

## 4. `JP-EQUITY-TOSTNET3-BUYBACK-TRAP` — Japan equity ToSTNeT-3 off-auction buyback misclassified as continuous-session buying

**日本語タイトル**: 日本株 ToSTNeT-3（自己株式立会外買付取引）をザラ場市場買付と誤認する罠

- **Severity**: `MEDIUM` | **Category**: `japan_equity_edinet_filings`
- **Search Signatures**: `ToSTNeT-3` / `自己株式立会外買付取引` / `立会外買付` / `EDINET API v2` / `大量保有報告書` / `share buyback announcement zero price impact`
- **Symptom (EN)**: Share buyback disclosures parsed naively from EDINET or press releases show zero continuous-session (ザラ場) bid pressure despite large announced JPY totals.
- **症状 (JA)**: 巨額の自己株式取得開示にもかかわらず、ザラ場の買い圧力が全く発生せず、イベント駆動バックテストが実戦と乖離する現象。
- **Root Cause (EN)**: ToSTNeT-3 executes off-auction at the prior day's closing price at 08:45 JST, frequently absorbing a single block holder's exit rather than creating multi-week continuous open-market (市場買付 / trust) order-book demand.
- **根本原因 (JA)**: ToSTNeT-3 は 08:45 JST に前日終値で立会外約定する仕組みであり、大株主の売却玉を一度に吸収するケースが多いため、通常の市場買付（信託買付等）のようなザラ場需給改善が生じません。
- **Deterministic Fix (EN)**: Classify disclosure execution method BEFORE scoring buyback intensity: exclude ToSTNeT-3 blocks from open-market pressure models and isolate activist 5% filings using get_edinet_activist_and_buyback_weather and get_us_jp_insider_filings_and_macro_register (PDL 1.0 open data).
- **解決策 (JA)**: EDINET 開示の取得方法を事前分類し、ToSTNeT-3 を通常の市場買付から分離除外します。PDL 1.0 準拠の get_edinet_activist_and_buyback_weather と get_us_jp_insider_filings_and_macro_register で構造化済みの指標を参照できます。
- **Related MCP Tools**: `get_edinet_activist_and_buyback_weather`, `get_us_jp_insider_filings_and_macro_register`
- **Endpoints**: `/api/v1/public/filings-macro-radar`, `/api/v1/pro/edinet-weather`

```python
def is_open_market_buyback(disclosure_text: str) -> bool:
    off_auction_markers = ("ToSTNeT-3", "自己株式立会外買付取引", "立会外買付")
    return not any(m in disclosure_text for m in off_auction_markers)
```

## 5. `TSE-T2-ZERO-POSTAL-RECORD-DATE` — TSE T+2 record-date physical postal mail triggered despite e-delivery settings

**日本語タイトル**: 電子交付設定でも権利付き最終日（T+2）跨ぎで株主郵送物が届く仕様

- **Severity**: `MEDIUM` | **Category**: `japan_equity_settlement`
- **Search Signatures**: `権利付き最終日` / `T+2` / `株主総会招集通知` / `配当金計算書` / `郵便物ゼロ` / `TSE settlement record-date physical mail`
- **Symptom (EN)**: Cash equity holders receive physical shareholder meeting notices (株主総会招集通知) or dividend statements (配当金計算書) even after enabling broker e-delivery (電子交付).
- **症状 (JA)**: 証券会社で電子交付をオンにしていても、権利付き最終日（基準日の2営業日前）の 15:30 JST を跨いで現物株を保有すると紙の株主総会招集通知・配当金計算書が郵送されます。
- **Root Cause (EN)**: Holding Japanese cash equities past 15:30 JST on record_date - 2 business days (権利付き最終日) records the investor on the issuer's T+2 shareholder registry (株主名簿), which triggers issuer-sent statutory postal mail independently of broker settings.
- **根本原因 (JA)**: 権利付き最終日の大引け（15:30 JST）跨ぎは発行体の株主名簿へ記載される条件のため、証券会社の電子交付設定とは無関係に発行体・信託銀行から法定郵送物が発送されます。
- **Deterministic Fix (EN)**: Enforce a mandatory flat gate before 15:15-15:30 JST on T+2 record dates (権利付き最終日) for zero-postal cash workflows, OR express directional-neutral equity dispersion exposure via 24/7 on-chain synthetic equities (HIP-3 xyz + S1-Gaia).
- **解決策 (JA)**: 郵送物ゼロ運用の場合は権利付き最終日の 15:15〜15:30 JST までに現物を必ずフラット化します。代替として 24/7 オンチェーン合成株式（HIP-3 xyz + S1-Gaia）での分散運用も検討できます。
- **Related MCP Tools**: `get_edinet_activist_and_buyback_weather`, `check_pretrade_canary_gatekeeper`
- **Endpoints**: `/open-blueprint`, `/api/v1/public/open-blueprint`

```python
def must_flatten_for_zero_postal(is_t_minus_2_record_date: bool, jst_hhmm: int) -> bool:
    return bool(is_t_minus_2_record_date and jst_hhmm >= 1515)
```

## 6. `CLOUDFLARE-1010-PYTHON-URLLIB-AND-730MS-RTT` — Cloudflare workers.dev error code 1010 on Python-urllib & Tokyo->HL 730ms L1 RTT wall

**日本語タイトル**: Cloudflare workers.dev の error code: 1010（Python-urllib 403）＆ 東京->HL 730ms 往復遅延

- **Severity**: `HIGH` | **Category**: `edge_http_and_execution_physics`
- **Search Signatures**: `urllib.error.HTTPError: HTTP Error 403: Forbidden` / `error code: 1010` / `Python-urllib` / `workers.dev` / `730ms RTT` / `619-993ms` / `~40% one-leg miss HL_ALO_FIRST`
- **Symptom (EN)**: Bare Python urllib.request.urlopen() against *.workers.dev fails immediately with HTTP 403 'error code: 1010' before Worker code executes. Separately, thin-spread HL_ALO_FIRST bots suffer ~40% single-leg misses despite ~0.5ms CloudFront TCP RTT.
- **症状 (JA)**: 標準 Python urllib.request.urlopen() を *.workers.dev に叩くと HTTP 403 'error code: 1010' で即拒否されます。また東京 CloudFront の TCP 遅延は 0.5ms でも、HL L1 合意 ACK RTT は 730ms あります。
- **Root Cause (EN)**: Cloudflare's shared *.workers.dev zone blocks the default User-Agent: Python-urllib/* header at the edge (code 1010) before invoking the Worker. On execution physics, Tokyo-to-Hyperliquid L1 order send-to-ack RTT measures 619-993ms (p50 730ms, p90 940ms), exposing stale passive/thin-spread quotes to ~40% leg-miss adverse selection.
- **根本原因 (JA)**: Cloudflare 共有の *.workers.dev ゾーンはデフォルトの User-Agent: Python-urllib/* をWorker 到達前にエッジで遮断（error code: 1010）します。また実測の東京->HL L1 注文往復は 619-993ms（p50 730ms / p90 940ms）あるため、薄サヤ HL_ALO_FIRST は約40%片足外れします。
- **Deterministic Fix (EN)**: Always set an explicit User-Agent header (apex-hl-oracle/1.2), install the zero-dep SDK (pip install apex-hl-oracle), or fetch bare-urllib-compatible static GitHub Raw mirrors (/llms.txt and /ERROR_STRING_DICTIONARY.md). Model 730ms physics before deploying using simulate_chronos_730ms_reality_backtest.
- **解決策 (JA)**: urllib 利用時は明示的に User-Agent: apex-hl-oracle/1.2 を付与するか、ゼロ依存 SDK （pip install apex-hl-oracle）、または素の urllib でも読める GitHub Raw ミラー（llms.txt / ERROR_STRING_DICTIONARY.md）を使用します。730ms 物理検証は simulate_chronos_730ms_reality_backtest で実行できます。
- **Related MCP Tools**: `simulate_chronos_730ms_reality_backtest`
- **Endpoints**: `/api/v1/public/chronos-reality-sim`, `/api/v1/public/error-dictionary`

```python
import urllib.request
req = urllib.request.Request(
    "https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/error-dictionary",
    headers={"User-Agent": "apex-hl-oracle/1.2"},
)
with urllib.request.urlopen(req, timeout=10) as resp:
    print(resp.status, len(resp.read()))
```

## Compliance & License

- `license: MIT` | `warranty: AS-IS` | `dry_run_default: true`
- `investment_advice: false` | `trading_signal: false` | `personalized_recommendation: false` | `profit_guarantee: false`
