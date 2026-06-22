# デモ#01 — 株価チャートを自動表示するツール

対応動画: 「Claude Codeで株価チャートを5分で自動表示するツールを作る」

`yfinance` で株価を取得し、終値＋移動平均＋出来高を1枚のチャートにして、画面表示＆PNG保存します。コードの知識がなくても、AIに日本語で頼むだけで作れる、というのを実演するための教材コードです。

## セットアップ

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install yfinance matplotlib pandas
```

## 使い方

```bash
python stock_chart.py AAPL --period 1y          # アップル（1年）
python stock_chart.py 7203.T --period 1y        # トヨタ（日本株は末尾に .T）
python stock_chart.py 7203.T --sma 25 75        # 移動平均の日数を指定
```

## つまずきポイント（動画の見せ場）

1. **日本株は `.T` が必要** — `7203` ではデータが取れず、`7203.T` で取得できる。
2. **移動平均が出ない** — `--period 1mo` のように期間が短いと、75日分のデータが無く移動平均が計算できない。`--period 1y` にすると表示される。

## 免責

本コードは技術解説（学習・研究）用です。特定銘柄の売買を推奨するものではありません。銘柄コードは例示です。詳しくはリポジトリ直下の [DISCLAIMER.md](../../DISCLAIMER.md) を参照してください。
