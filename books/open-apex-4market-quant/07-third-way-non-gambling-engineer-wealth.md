---
title: "第7章 エンジニアの第3の資産運用：非ギャンブル構造運用とAwesome比較マップ"
---

※ 本章は MIT / AS-IS ライセンスの教育・技術解説資料であり、`investment_advice: false`・`trading_signal: false`・`dry_run_default: true` の中立な記述です。

## 1. 4軸で俯瞰するエンジニアの資産運用

ソフトウェアエンジニアが自身の資産運用を考える際、よく知られた選択肢は大きく4つの軸に整理できます。

### AXIS-1-PASSIVE-INDEX-BETA: 長期インデックス積立（NISA・全世界株式ベータ）
- 英語表記: Long-Term Passive Index Investing (NISA / Global Equity Index)
- 概要: 開発スキル不要の堅実な長期基盤だが、株式市場下落局面で -30%〜-50% のベータ変動をそのまま被り、エンジニア固有の実装優位は活かせない。
- 役割: 税制優遇枠を使った長期コア資産形成レイヤー。（方向ギャンブル: `false` / 受託営業: `false`）

### AXIS-2-SELF-HOSTED-PORTFOLIO-LEDGERS: セルフホスト資産台帳・リバランス最適化（Ghostfolio / Beancount / Ledger）
- 英語表記: Self-Hosted Wealth Ledgers & Rebalance Optimizers (Ghostfolio / Beancount / Ledger)
- 概要: Ghostfolio やプレーンテキスト複式簿記 Beancount/Ledger、税・乖離リバランス計算機など、資産管理の透明性を飛躍的に高める不可欠なOSS基盤。ただし単体では市場構造の超過収益は生み出さない。
- 役割: 正確な複式簿記・損益通貨分離・リバランス監視の台帳レイヤー。（方向ギャンブル: `false` / 受託営業: `false`）

### AXIS-3-STRUCTURAL-MARKET-NEUTRAL-MCP: 第3の道：コード×法定オープンデータ×リモートMCPによる非ギャンブル構造運用（Open-APEX）
- 英語表記: Third Way: Structural Market-Neutral Automation via Code, Statutory Open Data & Remote MCP (Open-APEX)
- 概要: 受託営業ゼロ・価格当てゼロの構造的エンジニア資産運用。物理遅延差（L1合意 730ms 対 東京Maker 1.7-3.5ms）、負手数料Makerリベート（純円 -2〜-6 bps・為替リスク 0.00%・05:45 JST ロールオーバー前遮断）、法定開示オープンデータ（金融庁 EDINET PDL 1.0 市場買付/ToSTNeT-3分離・東証 T+2 15:15 JST 郵送物ゼロ）、オンチェーン原子的Revert（Read-Precompile 0x0806 / 0x0807 / 0x0808）、L4透明マント（平時稼働 93.8%・重症逆選択マークアウト 1.62x 圧縮）を組み合わせる。
- 役割: 分散システム設計力と安全弁・公開MCP観測網を活かすエンジニア向け第3の柱。（方向ギャンブル: `false` / 受託営業: `false`）

### AXIS-4-DIRECTIONAL-GAMBLING-ANTIPATTERN: 除外アンチパターン：価格予測Bot・薄サヤ海外Taker・為替ドリフト錯覚
- 英語表記: Excluded Anti-Patterns: Directional Prediction Bots, Naive Thin-Spread Takers & FX-Drift Illusion
- 概要: 本書が明確に除外する領域：方向感やLLM予測に頼るデイトレBot、730ms往復遅延下で片足40.0%を取り逃がす薄サヤ海外Taker、およびドル円変動を売買収益と誤認する未ヘッジ為替ドリフト。
- 役割: 実弾投入前の検死・失敗回避教材としてのみ参照する。（方向ギャンブル: `true` / 受託営業: `false`）

## 2. 無料電子書籍・実証論文・JSON API リンク

- Open-APEX 教科書 PDF（Edge直結）: https://apex-headless-oracle.apex-micro-oracle.workers.dev/open-textbook.pdf
- Open-APEX 教科書 EPUB 3.0（GitHub Releases）: https://github.com/apex-micro-oracle/hl-l4-microstructure-oracle/releases/latest/download/open-apex-third-way-structural-ai-quant.epub
- 実証論文（HTML / Google Scholar対応）: https://apex-headless-oracle.apex-micro-oracle.workers.dev/paper
- 実証論文 PDF: https://apex-headless-oracle.apex-micro-oracle.workers.dev/paper.pdf
- フィルタ対応JSON API: `https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/awesome-quant`

## 3. 主要オープンソース・法定データ比較表

| カテゴリ | 名称 | 役割 | MCP対応 |
| --- | --- | --- | --- |
| `portfolio_ledger` | Ghostfolio (Self-Hosted Wealth Tracker) | プライバシー重視のセルフホスト型資産管理ダッシュボード。複数資産の配分乖離と純資産推移を可視化する定番OSS。 | `false` |
| `portfolio_ledger` | Beancount / Plain-Text Double-Entry Accounting | Git管理できるプレーンテキスト複式簿記。取得原価・多通貨照合・税務エクスポートの厳密な台帳基盤。 | `false` |
| `market_neutral_mcp` | Open-APEX Headless Oracle (apex-hl-oracle, 21 MCP Tools) | 外部依存ゼロPython SDKおよびStreamable HTTPリモートMCP。L4毒性観測・東京純円クロス気象・GAIA 9分野行列・0 USDC VIP接続を提供。 | `true` |
| `market_neutral_mcp` | Hyperliquid Read-Precompile Atomic Revert Pattern (0x0806 / 0x0807 / 0x0808) | HyperEVM上でL1オラクル・現物・BBO状態を直接参照し、条件不一致時は原子的Revertで守る設計仕様。 | `true` |
| `statutory_open_data` | Japan FSA EDINET PDL 1.0 Buyback & ToSTNeT-3 Filter | 金融庁EDINET法定開示（PDL 1.0）から市場買付とToSTNeT-3を厳密分離し、東証 T+2 15:15 JST 郵送物ゼロ規則と統合するオープンデータ。 | `true` |
| `statutory_open_data` | GAIA 9-Domain Open Benchmark (2,853 Pairs w/ Null Results) | NOAA・USGS・Steam・openFDA・連邦官報・AI速度・クラウド障害・Polygon為替・EDINET/SECの地球9分野×318銘柄（2,853ペア・無相関Null結果含む）公開ベンチマーク。 | `true` |
| `reality_crash_testing` | Chronos 730ms Consensus Latency Reality Simulator | 実測東京→L1往復遅延（619-993ms・中央値730ms・p90 940ms）を再現し、薄サヤTaker劣化を実弾投入前に可視化する検証ツール。 | `true` |
| `reality_crash_testing` | Chronos Adversarial Forge (1,620-Run Mutation Suite) | フラッシュクラッシュ・ロールオーバー急変・WS途絶などを1,620回変異注入し、安全弁の健全性を自動検証する敵対的ファザー。 | `true` |
| `execution_safety_audit` | Pure PnL & FX Illusion Doctor | ドル円評価損益ドリフトを純売買損益から厳密分離し、スナイパー逆選択ダメージを1コール監査する診断器。 | `true` |
| `execution_safety_audit` | API Error-String Reverse-Lookup Monopoly Dictionary | unifiedAccountゼロ証拠金誤認・HIP-3 asset_id計算・GMO ERR-5003/05:45遮断・ToSTNeT-3・T+2・Cloudflare 1010等の実戦エラー逆引き辞典。 | `true` |

## 4. 外部依存ゼロ 1行クイックスタート

```bash
pip install apex-hl-oracle
curl -s -A "apex-hl-oracle/1.2" https://apex-headless-oracle.apex-micro-oracle.workers.dev/api/v1/public/awesome-quant
```

全 **21** 個の読み取り専用リモートMCPツールはすべて `dry_run_default: true` で安全に検証できます。
