# デモ#03 — 移動平均・RSI を"自分で計算する"

対応動画: 「移動平均・RSIを自分で計算する（指標の中身を理解する）」

TAライブラリに頼らず、**移動平均(SMA)・RSI・MACD を pandas だけで自前計算**します。指標の中身が分かると、#02 のスクリーナーの点数の付け方を自由にいじれるようになります。

## セットアップ

```bash
pip install yfinance pandas matplotlib
```

## 使い方

```bash
python indicators.py 7203.T --period 1y
python indicators.py AAPL --period 1y --plot   # チャートもPNG保存
```

## 計算しているもの

| 指標 | 中身 |
|---|---|
| SMA(25/75) | 直近 N 日の終値の単純平均 |
| RSI(14) | 上げ幅の平均 ÷ (上げ幅+下げ幅)の平均 × 100。70超=買われすぎ / 30未満=売られすぎ |
| MACD | 短期EMA − 長期EMA。ヒストグラムがプラスに転じると上向きの勢い |

## 免責

技術解説（学習・研究）用です。出力は投資助言ではなく、買い/売りシグナルでもありません。銘柄コードは例示です。[DISCLAIMER.md](../../DISCLAIMER.md) を参照してください。
