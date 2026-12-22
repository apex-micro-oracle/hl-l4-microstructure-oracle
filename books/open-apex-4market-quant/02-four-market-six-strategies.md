---
title: "4市場6主力戦略の設計図（Open-Blueprint 全公開）"
---

Open-APEX は単一市場の短期予測に賭けるのではなく、**物理的なレイテンシ差・手数料リベート・制度上の締切時刻・開示オープンデータ** という4市場の構造的ゆがみを6戦略で組み合わせます。

## Market 1: Hyperliquid L4 & HIP-3 合成株式

1. **S1 Mode 2 Equity Dispersion Basket**: 方向性ペア（Mode 1）を完全隔離・停止し、インデックス基準に対する相対分散バスケットを受動 `Alo` Maker のみで構築。
2. **L4 Sniper Cloak & Bot Exhaustion Fade**: `:00 / :15 / :59` の `CLOCK_SYNC_BOT` や `REKT_CHASER_BOT` 集団突撃の**終了後**に受動流動性を供給。`SNIPER_TAKER_PRO` 1分バースト比 >= `2.0x` の間は即座に透明マント（板引き）を発動（平時稼働率 `93.8%`、深刻な逆選択マークアウト `1.62x` 低減）。

## Market 2: HyperEVM × HyperCore 原子裁定

3. **Sigma (Σ) Read-Precompile 原子裁定**: `2.0s` 離散ブロックの HyperEVM AMM と `80ms` HyperCore 板を **Read-Precompile `0x0806 / 0x0807 / 0x0808`** で照合し、条件不成立時はオンチェーン自動リバートで片足リスクゼロ（`CoreWriter 0x3333...3333` による Spot 2.0x 手数料枠貢献を含む）。

## Market 3: 東京純円クロス & 負の手数料リベート

4. **Lambda (Λ) 純円負の手数料ハーベスター**: 為替リスク `0.00%` の東京純円単一市場で `-2〜-6 bps` の Maker リベートと `0.00%` 建てヘッジを組合せ。`06:00 JST` のスワップ課金を避ける **`05:45 JST` 強制フラット** を厳守。
5. **Tokyo Pure-JPY Cross Subtraction X-Ray**: 海外 L4 Sniper 不在時のみ国内リテール平均回帰（OOS 回帰勝率 `73.25%〜76.04%`）を狙い、海外主導局面（`-0.93 bps` 逆行）は自動見送り。

## Market 4: 日本株ガバナンス開示（EDINET PDL 1.0）

6. **EDINET 5%大量保有・自社株買い & 東証 T+2 郵便ゼロ規則**: 金融庁 EDINET PDL 1.0 オープンデータから立会内自社株買いと `ToSTNeT-3` 罠を峻別。権利確定 **東証 `T+2 15:15 JST`** 強制決済ルールにより物理的な株主郵送物ゼロ・申告分離課税 `20.315%` の運用規律を担保。

---

## 免責・ライセンス（MIT / AS-IS / Dry-Run Default）

- 本コンテンツは市場構造・レイテンシ特性・安全弁設計を記述したオープン設計資料であり、投資助言・個別推奨・売買シグナル提供・利益保証ではありません。
- `license: MIT` / `warranty: AS-IS` / `dry_run_default: true`
- `investment_advice: false` / `trading_signal: false` / `personalized_recommendation: false` / `profit_guarantee: false`
- Open-Blueprint: https://apex-headless-oracle.apex-micro-oracle.workers.dev/open-blueprint
- PyPI 公式パッケージ (`pip install apex-hl-oracle`): https://pypi.org/project/apex-hl-oracle/
- Hyperliquid 公式紹介リンク（任意・最初の $25M 出来高で手数料4%割引 / 0 USDC All-Access VIP Pass）: https://app.hyperliquid.xyz/join/APEXORACLE（コード `APEXORACLE`）
