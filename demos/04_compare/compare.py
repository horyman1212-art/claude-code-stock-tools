"""
compare.py  —  デモ#04: 複数銘柄の値動きを1枚で比較する（正規化リターン）
YouTube「Claude Code × 投資システム」教材コード（学習・研究目的）

何をするか:
    複数銘柄を、開始時点を100に揃えて(正規化して)1枚のチャートに重ねる。
    株価の絶対額が違っても「どれが一番伸びたか」を同じ土俵で比較できる。
    期間リターンのランキングも表示する。

使い方:
    python compare.py 7203.T 6758.T 9984.T --period 1y
    python compare.py AAPL MSFT NVDA --period 6mo --plot

※本コードは「値動きの比較方法」の技術解説用です。特定銘柄の売買を推奨するものでは
  ありません。投資判断はご自身の責任で行ってください。
"""

import argparse
import sys

import pandas as pd
import yfinance as yf


def fetch_close(ticker: str, period: str) -> pd.Series | None:
    df = yf.download(ticker, period=period, auto_adjust=True, progress=False)
    if df is None or df.empty:
        return None
    if getattr(df.columns, "nlevels", 1) > 1:
        df.columns = df.columns.get_level_values(0)
    return df["Close"].rename(ticker)


def main():
    p = argparse.ArgumentParser(description="複数銘柄の値動きを正規化して比較（教材）")
    p.add_argument("tickers", nargs="+", help="銘柄コード（2つ以上）例: 7203.T 6758.T AAPL")
    p.add_argument("--period", default="1y", help="期間（例: 6mo, 1y, 2y）")
    p.add_argument("--plot", action="store_true", help="比較チャートをPNG保存する")
    args = p.parse_args()

    series = []
    for tk in args.tickers:
        s = fetch_close(tk, args.period)
        if s is None:
            print(f"  skip {tk}: データが取れません（日本株は .T が必要）", file=sys.stderr)
            continue
        series.append(s)
    if len(series) < 2:
        sys.exit("比較には2銘柄以上の有効なデータが必要です。")

    # 日付で揃えて、各銘柄を開始時点=100に正規化
    prices = pd.concat(series, axis=1).dropna()
    norm = prices / prices.iloc[0] * 100

    rets = (norm.iloc[-1] - 100).sort_values(ascending=False)
    print(f"# 期間リターン比較（{args.period} / {prices.index[0].date()}〜{prices.index[-1].date()}）")
    print("=" * 40)
    for rank, (tk, r) in enumerate(rets.items(), 1):
        bar = "█" * max(int(abs(r) / 3), 0)
        print(f"{rank}. {tk:<9} {r:+7.1f}%  {bar}")

    if args.plot:
        import matplotlib
        import matplotlib.pyplot as plt
        for font in ["Hiragino Sans", "Yu Gothic", "Noto Sans CJK JP"]:
            if any(font in f.name for f in matplotlib.font_manager.fontManager.ttflist):
                plt.rcParams["font.family"] = font
                break
        plt.rcParams["axes.unicode_minus"] = False

        fig, ax = plt.subplots(figsize=(12, 6))
        for col in norm.columns:
            ax.plot(norm.index, norm[col], label=col, linewidth=1.4)
        ax.axhline(100, color="#999", ls="--", lw=0.8)
        ax.set_title(f"値動き比較（開始時点=100に正規化 / {args.period}）")
        ax.set_ylabel("正規化価格（開始=100）")
        ax.legend(loc="upper left"); ax.grid(alpha=0.3)
        fig.tight_layout()
        out = "compare_chart.png"
        fig.savefig(out, dpi=120)
        print(f"\n保存しました: {out}")

    print("\n※値動きの比較方法の解説です。買い推奨でもシグナルでもありません。投資は自己責任で。")


if __name__ == "__main__":
    main()
