# stock-system-yt

**Claude Code で「自分専用の株分析ツール」をゼロから作る** — YouTube チャンネルのデモコード集＆台本リポジトリ。

各動画で実際に作るツールを、コピペで動く形で公開しています。AIに日本語で頼むだけで、コードの知識がなくても自分用の投資分析ツールが作れる、というのを実演するための教材です。

> ⚠️ **これは投資助言ではありません。** 本リポジトリは「ツールの作り方」の技術解説（学習・研究）であり、特定銘柄の売買推奨やシグナル配信は一切行いません。詳細は [DISCLAIMER.md](./DISCLAIMER.md)。

## デモ一覧

| # | デモ | 内容 | データ |
|---|---|---|---|
| 01 | [株価チャート](./demos/01_chart/) | 終値＋移動平均＋出来高を自動表示 | yfinance（無料・登録不要） |
| 02 | [スクリーナー](./demos/02_screener/) | 銘柄をスコア化して並べる（過熱は減点） | yfinance |
| 05 | [ウォッチリスト](./demos/05_watchlist/) | 朝の点検ボードを自動表示 | yfinance |

> 番号は動画シリーズの公開順に対応（入口10本 → 中級10本 → 上級10本）。中級以降は順次追加予定。

## クイックスタート

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python demos/01_chart/stock_chart.py AAPL --period 1y
python demos/02_screener/screener.py 7203.T 6758.T AAPL MSFT
python demos/05_watchlist/watchlist.py
```

> 日本株は銘柄コードの末尾に `.T` が必要です（例: トヨタ = `7203.T`）。

## リポジトリ構成

```
stock-system-yt/
├── demos/            各動画で作るツール（コピペで動く・GitHub公開資産）
│   ├── 01_chart/
│   ├── 02_screener/
│   └── 05_watchlist/
├── content/          動画の台本・投稿カレンダー（非公開運用も可）
│   ├── scripts/
│   └── calendar.md
├── docs/             設計メモ・参照実装
├── requirements.txt
└── DISCLAIMER.md
```

## ライセンス・サポート方針

コードは自由に使えますが、**売り切り・サポートなし**の教材です。投資成果に関するお問い合わせには対応しません（[DISCLAIMER.md](./DISCLAIMER.md)）。
