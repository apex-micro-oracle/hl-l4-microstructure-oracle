---
title: "6大安全弁と4層OpSec ― 事故をゼロにするハードウェア規律"
---

すべての戦略コードは MIT で公開していますが、実弾前の生死を分けるのは **6大安全弁** と **`evaluate_live_brain_gate` の1行フェイルクローズ分離** です。

## 6大安全弁の不変条件

| # | 安全弁 | 不変条件 |
| :--- | :--- | :--- |
| 1 | スクラッチ＆純損益シールド | `pure_trading_pnl_jpy = total_realized_pnl_jpy - fx_revaluation_pnl_jpy > 0` |
| 2 | 損失キャップ＆ラッチ | サイクル/日次損失上限または異常検知で即座に新規エントリー遮断 |
| 3 | ロット・証拠金97.5%上限・1.8 tick | 証拠金使用率上限 `97.5%`、粗い呼値市場は `1.8 tick` クッション必須 |
| 4 | 逆選択＆OTRクールダウン | 連続逆選択や過大な発注対約定比（OTR）で自動冷却バックオフ |
| 5 | 時刻遮断 | メンテ・`05:45 JST` ロールオーバー・東証 `T+2 15:15 JST`・年末 `2027-12-31 23:50 JST` |
| 6 | 冪等 Post-Only / Alo / 原子リバート | 成行追いかけを禁止し、不成立時は安全にキャンセル・リバート |

## 1行フェイルクローズ分離（`evaluate_live_brain_gate`）

戦略ロジックはすべてローカルで `dry_run=True` 既定のまま動作し、発注直前に1行だけリアルタイム気象庁オラクル（L4毒フロー / Polygonマクロ / 東京純円クロス / EDINET）を問い合わせます。応答欠損や異常レジーム時は **フェイルクローズ（見送り）** します。

## 4層OpSec 検問（公開資産ゼロリーク保証）

- Layer 1: 内部識別子・ローカルパス・鍵変数名の混入ゼロ
- Layer 2: 64桁hex秘密値・IPv4リテラル・未許可40桁EVMアドレスの混入ゼロ
- Layer 3: 生板情報・国内生価格・J-Quants生値の再配布ゼロ
- Layer 4: 助言表現・冷たい断定表現の禁止、`MIT / AS-IS / dry_run_default: true` 必須

---

## 免責・ライセンス（MIT / AS-IS / Dry-Run Default）

- 本コンテンツは市場構造・レイテンシ特性・安全弁設計を記述したオープン設計資料であり、投資助言・個別推奨・売買シグナル提供・利益保証ではありません。
- `license: MIT` / `warranty: AS-IS` / `dry_run_default: true`
- `investment_advice: false` / `trading_signal: false` / `personalized_recommendation: false` / `profit_guarantee: false`
- Open-Blueprint: https://apex-headless-oracle.apex-micro-oracle.workers.dev/open-blueprint
- PyPI 公式パッケージ (`pip install apex-hl-oracle`): https://pypi.org/project/apex-hl-oracle/
- Hyperliquid 公式紹介リンク（任意・最初の $25M 出来高で手数料4%割引 / 0 USDC All-Access VIP Pass）: https://app.hyperliquid.xyz/join/APEXORACLE（コード `APEXORACLE`）
