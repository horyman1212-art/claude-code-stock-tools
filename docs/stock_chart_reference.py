"""
stock_chart.py  —  デモ#01: 株価チャートを自動表示するツール
YouTube「Claude Code × 投資システム」教材コード（学習・研究目的）

使い方:
    python stock_chart.py 7203.T          # トヨタ（日本株は .T を付ける）
    python stock_chart.py AAPL --period 1y
    python stock_chart.py 7203.T --sma 25 75

※本コードは技術解説用です。特定銘柄の売買を推奨するものではありません。
"""

import argparse
import sys

import matplotlib
import matplotlib.pyplot as plt
import yfinance as yf


def fetch(ticker: str, period: str):
    """株価データを取得して、Close と出来高の Series を返す。"""
    df = yf.download(ticker, period=period, auto_adjust=True, progress=False)
    if df is None or df.empty:
        sys.exit(f"データが取れませんでした。ティッカーを確認してください（日本株は末尾に .T が必要）: {ticker}")

    # 新しい yfinance は単一銘柄でも列が MultiIndex になることがある。
    # ここで1階層に潰しておくと後段がシンプルになる（動画で詰まるポイント）。
    if getattr(df.columns, "nlevels", 1) > 1:
        df.columns = df.columns.get_level_values(0)
    return df


def plot(df, ticker: str, smas):
    """終値＋移動平均＋出来高を1枚に描画して PNG 保存＆表示。"""
    close = df["Close"]
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(12, 7), sharex=True,
        gridspec_kw={"height_ratios": [3, 1]},
    )

    ax1.plot(df.index, close, label="終値", linewidth=1.6, color="#1b1b1b")
    for w in smas:
        ax1.plot(df.index, close.rolling(w).mean(), label=f"{w}日移動平均", linewidth=1.1)
    ax1.set_title(f"{ticker} 株価", fontsize=14)
    ax1.legend(loc="upper left")
    ax1.grid(alpha=0.3)

    ax2.bar(df.index, df["Volume"], color="#9aa0a6", width=1.0)
    ax2.set_ylabel("出来高")
    ax2.grid(alpha=0.3)

    fig.tight_layout()
    out = f"{ticker.replace('.', '_')}_chart.png"
    fig.savefig(out, dpi=120)
    print(f"保存しました: {out}")
    plt.show()


def main():
    p = argparse.ArgumentParser(description="株価チャートを自動表示するツール")
    p.add_argument("ticker", help="銘柄コード（例: 7203.T, AAPL）")
    p.add_argument("--period", default="6mo", help="期間（例: 1mo, 6mo, 1y, 5y）")
    p.add_argument("--sma", nargs="*", type=int, default=[25, 75], help="移動平均の日数")
    args = p.parse_args()

    # 日本語が□（豆腐）にならないようフォントを設定（環境に合わせて調整）
    for font in ["Hiragino Sans", "Yu Gothic", "Noto Sans CJK JP", "IPAexGothic"]:
        if any(font in f.name for f in matplotlib.font_manager.fontManager.ttflist):
            plt.rcParams["font.family"] = font
            break
    plt.rcParams["axes.unicode_minus"] = False

    df = fetch(args.ticker, args.period)
    plot(df, args.ticker, args.sma)


if __name__ == "__main__":
    main()
