---
title: "依存ゼロ `apex-hl-oracle` SDK と 0 USDC All-Access VIP MCP 連携"
---

外部サードパーティ依存ゼロ（Python 3.9+ 標準ライブラリのみ）の軽量 SDK により、数秒で 4市場設計図の参照と `Live-Brain` ゲート検証を始められます。

## インストールと Dry-Run 実行

```bash
pip install apex-hl-oracle
apex-hl-oracle blueprint
apex-hl-oracle demo-dry-run
```

## 8つの MCP ツールと 0 USDC All-Access VIP Pass

- Remote MCP (`streamable-http`): `https://apex-headless-oracle.apex-micro-oracle.workers.dev/mcp`
- 設計図 HTML / JSON: `https://apex-headless-oracle.apex-micro-oracle.workers.dev/open-blueprint` | `https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/open-blueprint`
- エージェント索引: `https://apex-headless-oracle.apex-micro-oracle.workers.dev/llms.txt` | `https://apex-headless-oracle.apex-micro-oracle.workers.dev/llms-full.txt`
- 公開 GitHub リポジトリ: https://github.com/apex-micro-oracle/hl-l4-microstructure-oracle
- 無料枠: 15分粒度気象・履歴・オープン設計図・`diagnose_adverse_fill_and_latency_window`（敗戦解剖）
- 0 USDC VIP パス: `APEXORACLE` 経由アカウントの EIP-191 署名で全8 MCP ツール（リアルタイム気象・東京純円・Polygonマクロ・EDINET）へ **0 USDC** アクセス
- 従量課金 x402 受取設定: 公開エッジ `/api/v1/pro/realtime-bundle` の HTTP 402 `PAYMENT-REQUIRED` ヘッダーで動的に確認できます。

署名鍵は環境変数 `APEX_VIP_SIGNING_KEY` でのみ管理し、ソースコードや Git リポジトリには絶対に含めないでください。

---

## 免責・ライセンス（MIT / AS-IS / Dry-Run Default）

- 本コンテンツは市場構造・レイテンシ特性・安全弁設計を記述したオープン設計資料であり、投資助言・個別推奨・売買シグナル提供・利益保証ではありません。
- `license: MIT` / `warranty: AS-IS` / `dry_run_default: true`
- `investment_advice: false` / `trading_signal: false` / `personalized_recommendation: false` / `profit_guarantee: false`
- Open-Blueprint: https://apex-headless-oracle.apex-micro-oracle.workers.dev/open-blueprint
- PyPI 公式パッケージ (`pip install apex-hl-oracle`): https://pypi.org/project/apex-hl-oracle/
- Hyperliquid 公式紹介リンク（任意・最初の $25M 出来高で手数料4%割引 / 0 USDC All-Access VIP Pass）: https://app.hyperliquid.xyz/join/APEXORACLE（コード `APEXORACLE`）
