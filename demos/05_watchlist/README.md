# デモ#05 — 自分のウォッチリスト点検ボード

対応動画: 「Claude Codeで"毎朝の銘柄チェック"を自動化するツールを作る」

`watchlist.json` に登録した銘柄を `yfinance` でまとめて取得し、**現在値・前日比・52週レンジ内の位置・MA25 との位置関係**を1枚の表で表示します。「自分専用の朝の点検ボード」を作るイメージです。

## セットアップ

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install yfinance pandas
```

## 使い方

```bash
python watchlist.py                 # watchlist.json を読んで一覧表示
python watchlist.py --add 7203.T    # 銘柄を追加
python watchlist.py --remove 7203.T # 銘柄を削除
python watchlist.py --list          # 登録銘柄を表示
```

初回実行時、サンプルの `watchlist.json` が自動生成されます（中立的な大型株の例）。あとは `--add` / `--remove` で自分の銘柄に入れ替えてください。

## 表示の見方

- **前日比%** — 前営業日終値からの変化率（▲上昇 / ▼下落）
- **52週位置** — 過去1年の安値を0%・高値を100%とした時の現在地
- **MA25** — 25日移動平均より上か下か

## 免責

本コードは「自分用の確認ツールの作り方」の技術解説（学習・研究）用です。買い/売りシグナルの配信ではなく、投資助言でもありません。銘柄コードは例示です。リポジトリ直下の [DISCLAIMER.md](../../DISCLAIMER.md) を参照してください。
