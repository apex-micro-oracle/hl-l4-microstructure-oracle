---
title: "なぜSim勝者が実戦で負けるのか ― 43戦敗戦解剖と730msの壁"
---

本稿は **対人ゼロ・非ギャンブルの構造的資産運用** を志向する上流ソフトウェアエンジニア向けに、机上シミュレーションと実戦執行のギャップを定量解剖する記録です。

## 1. 43戦の初期敗戦解剖（4W-39L）が示した2大構造欠陥

1. **Hyperliquid L1 コンセンサス往復 RTT の壁**: 実測 `619-993ms`（`p50=730ms`, `p90=940ms`）。東京国内の CloudFront TCP（約 `0.5ms`）や国内取引所 Maker RTT（約 `1.7-3.5ms`）と比べると約200倍以上の非対称性があります。
2. **薄サヤ片足ミス率約40%**: 730ms の待ち時間に海外 L4 Sniper の逆選択バーストが割り込み、単純な薄利 Taker や `HL_ALO_FIRST` の両建ては約40%で片足のみ約定して削られます。

## 2. 為替錯覚を剥ぐ純取引ゲート（`pure_trading_pnl_jpy > 0`）

円建て口座では USD/JPY の円安ドリフトが取引損失を覆い隠します。そこで損益を以下のように分離します。

```text
pure_trading_pnl_jpy = total_realized_pnl_jpy - fx_revaluation_pnl_jpy
gate_requirement: pure_trading_pnl_jpy > 0 かつ Profit Factor >= 1.3
```

この分離により方向性モードや薄い三角裁定のマイナス期待値が即座に露出し、撤退・剪定を経て実戦ゲートはパチンコ型の期待値割れから構造的優位性 **PF 1.66〜2.11** 帯へ引き上がりました。

## 3. 無料診断 MCP ツールで敗戦を自動検死

約定時刻と損失 bps を `https://apex-headless-oracle.apex-micro-oracle.workers.dev/mcp` の無料ツール `diagnose_adverse_fill_and_latency_window` に渡すだけで、730ms RTT 窓・L4 Sniper バースト・時計境界スタンピードとの重なりを構造分析できます。

---

## 免責・ライセンス（MIT / AS-IS / Dry-Run Default）

- 本コンテンツは市場構造・レイテンシ特性・安全弁設計を記述したオープン設計資料であり、投資助言・個別推奨・売買シグナル提供・利益保証ではありません。
- `license: MIT` / `warranty: AS-IS` / `dry_run_default: true`
- `investment_advice: false` / `trading_signal: false` / `personalized_recommendation: false` / `profit_guarantee: false`
- Open-Blueprint: https://apex-headless-oracle.apex-micro-oracle.workers.dev/open-blueprint
- PyPI 公式パッケージ (`pip install apex-hl-oracle`): https://pypi.org/project/apex-hl-oracle/
- Hyperliquid 公式紹介リンク（任意・最初の $25M 出来高で手数料4%割引 / 0 USDC All-Access VIP Pass）: https://app.hyperliquid.xyz/join/APEXORACLE（コード `APEXORACLE`）
