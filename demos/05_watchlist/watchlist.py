"""
watchlist.py  —  デモ#05: 自分のウォッチリストを一覧表示するツール
YouTube「Claude Code × 投資システム」教材コード（学習・研究目的）

何をするか:
    watchlist.json に登録した銘柄を yfinance でまとめて取得し、
    現在値・前日比・52週レンジの中の位置・MA25 との位置関係を
    1枚の表で表示する。「自分専用の朝の点検ボード」を作るイメージ。

使い方:
    python watchlist.py                       # watchlist.json を読んで一覧表示
    python watchlist.py --add 7203.T          # 銘柄を追加
    python watchlist.py --remove 7203.T       # 銘柄を削除
    python watchlist.py --list                # 登録銘柄を表示

※本コードは「自分用の確認ツールの作り方」の解説用です。特定銘柄の売買を
  推奨するものでも、買い/売りシグナルを配信するものでもありません。
  投資判断はご自身の責任で行ってください。
"""

import argparse
import json
import sys
from pathlib import Path

import pandas as pd
import yfinance as yf

WATCHLIST_FILE = Path(__file__).with_name("watchlist.json")
# 初期ウォッチリスト（中立的な大型株の例示）
DEFAULT = ["7203.T", "6758.T", "9984.T", "AAPL", "MSFT"]


def load() -> list[str]:
    if WATCHLIST_FILE.exists():
        return json.loads(WATCHLIST_FILE.read_text())
    save(DEFAULT)
    return list(DEFAULT)


def save(tickers: list[str]) -> None:
    WATCHLIST_FILE.write_text(json.dumps(tickers, ensure_ascii=False, indent=2))


def fetch(ticker: str) -> pd.DataFrame | None:
    df = yf.download(ticker, period="1y", auto_adjust=True, progress=False)
    if df is None or df.empty:
        return None
    if getattr(df.columns, "nlevels", 1) > 1:
        df.columns = df.columns.get_level_values(0)
    return df


def row(ticker: str) -> dict | None:
    df = fetch(ticker)
    if df is None or len(df) < 2:
        print(f"  skip {ticker}: データが取れません（日本株は .T が必要）", file=sys.stderr)
        return None
    close = df["Close"]
    price = float(close.iloc[-1])
    prev = float(close.iloc[-2])
    chg = (price / prev - 1) * 100

    hi52 = float(df["High"].max())
    lo52 = float(df["Low"].min())
    pos52 = (price - lo52) / (hi52 - lo52) * 100 if hi52 > lo52 else 50.0

    ma25 = float(close.rolling(25).mean().iloc[-1])
    vs_ma25 = "上" if price > ma25 else "下"

    return {
        "ticker": ticker,
        "price": round(price, 1),
        "chg": round(chg, 2),
        "pos52": round(pos52, 0),
        "vs_ma25": vs_ma25,
        "as_of": str(df.index[-1].date()),
    }


def show(tickers: list[str]) -> None:
    print(f"# ウォッチリスト（{len(tickers)}銘柄）", flush=True)
    rows = []
    for tk in tickers:
        r = row(tk)
        if r:
            rows.append(r)
    print("\n" + "=" * 64)
    print(f"{'銘柄':<9}{'現在値':>10}{'前日比%':>9}{'52週位置':>9}{'MA25':>6}  日付")
    print("=" * 64)
    for r in rows:
        arrow = "▲" if r["chg"] > 0 else ("▼" if r["chg"] < 0 else "−")
        print(f"{r['ticker']:<9}{r['price']:>10.1f}{arrow}{r['chg']:>7.2f}"
              f"{r['pos52']:>7.0f}%{r['vs_ma25']:>6}  {r['as_of']}")
    print("\n※52週位置=過去1年の安値0%〜高値100%。買い推奨ではありません。投資は自己責任で。")


def main():
    p = argparse.ArgumentParser(description="自分のウォッチリストを一覧表示するツール（教材）")
    p.add_argument("--add", metavar="TICKER", help="銘柄を追加")
    p.add_argument("--remove", metavar="TICKER", help="銘柄を削除")
    p.add_argument("--list", action="store_true", help="登録銘柄を表示")
    args = p.parse_args()

    tickers = load()

    if args.add:
        if args.add not in tickers:
            tickers.append(args.add)
            save(tickers)
            print(f"追加しました: {args.add}")
        else:
            print(f"既に登録済み: {args.add}")
        return
    if args.remove:
        if args.remove in tickers:
            tickers.remove(args.remove)
            save(tickers)
            print(f"削除しました: {args.remove}")
        else:
            print(f"登録されていません: {args.remove}")
        return
    if args.list:
        print("登録銘柄:", ", ".join(tickers))
        return

    show(tickers)


if __name__ == "__main__":
    main()
