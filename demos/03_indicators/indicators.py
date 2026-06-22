"""
indicators.py  —  デモ#03: 移動平均・RSI を"自分で計算する"
YouTube「Claude Code × 投資システム」教材コード（学習・研究目的）

何をするか:
    TAライブラリに頼らず、移動平均(SMA)・RSI・MACD を pandas だけで自前計算する。
    「指標の中身」を理解できると、スクリーナーの点数の付け方を自由にいじれるようになる。
    最新値をプリントし、--plot でチャート保存もできる。

使い方:
    python indicators.py 7203.T --period 1y
    python indicators.py AAPL --period 1y --plot

※本コードは「指標の計算方法」の技術解説用です。特定銘柄の売買を推奨するものでは
  ありません。出力は投資助言ではありません。投資判断はご自身の責任で行ってください。
"""

import argparse
import sys

import pandas as pd
import yfinance as yf


def fetch(ticker: str, period: str) -> pd.DataFrame | None:
    df = yf.download(ticker, period=period, auto_adjust=True, progress=False)
    if df is None or df.empty:
        return None
    if getattr(df.columns, "nlevels", 1) > 1:
        df.columns = df.columns.get_level_values(0)
    return df


def sma(close: pd.Series, window: int) -> pd.Series:
    """単純移動平均 = 直近 window 日の終値の平均。"""
    return close.rolling(window).mean()


def rsi(close: pd.Series, period: int = 14) -> pd.Series:
    """RSI = 上昇幅の平均 ÷ (上昇幅+下落幅)の平均。0〜100。
    70超で買われすぎ、30未満で売られすぎ、とよく言われる。"""
    delta = close.diff()
    gain = delta.clip(lower=0).rolling(period).mean()       # 上げ幅の平均
    loss = (-delta.clip(upper=0)).rolling(period).mean()    # 下げ幅の平均
    rs = gain / loss.replace(0, pd.NA)
    return 100 - 100 / (1 + rs)


def macd(close: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9):
    """MACD = 短期EMA - 長期EMA。シグナル線はその EMA。
    ヒストグラム(=MACD - シグナル)がプラスに転じると上向きの勢い。"""
    ema_fast = close.ewm(span=fast, adjust=False).mean()
    ema_slow = close.ewm(span=slow, adjust=False).mean()
    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=signal, adjust=False).mean()
    hist = macd_line - signal_line
    return macd_line, signal_line, hist


def main():
    p = argparse.ArgumentParser(description="移動平均・RSI・MACDを自前計算する（教材）")
    p.add_argument("ticker", help="銘柄コード（例: 7203.T, AAPL）")
    p.add_argument("--period", default="1y", help="期間（例: 6mo, 1y）")
    p.add_argument("--plot", action="store_true", help="チャートをPNG保存する")
    args = p.parse_args()

    df = fetch(args.ticker, args.period)
    if df is None or len(df) < 80:
        sys.exit(f"データ不足です（日本株は末尾に .T が必要）: {args.ticker}")

    close = df["Close"]
    ma25, ma75 = sma(close, 25), sma(close, 75)
    rsi14 = rsi(close, 14)
    macd_line, signal_line, hist = macd(close)

    price = float(close.iloc[-1])
    print(f"# {args.ticker}  終値 {price:.1f}  ({df.index[-1].date()})")
    print(f"  MA25 : {ma25.iloc[-1]:.1f}   （価格は MA25 の{'上' if price > ma25.iloc[-1] else '下'}）")
    print(f"  MA75 : {ma75.iloc[-1]:.1f}")
    print(f"  RSI  : {rsi14.iloc[-1]:.1f}   "
          f"（{'買われすぎ寄り' if rsi14.iloc[-1] > 70 else '売られすぎ寄り' if rsi14.iloc[-1] < 30 else '中立'}）")
    print(f"  MACDヒスト : {hist.iloc[-1]:+.2f}   "
          f"（{'上向きの勢い' if hist.iloc[-1] > 0 else '下向きの勢い'}）")

    if args.plot:
        import matplotlib
        import matplotlib.pyplot as plt
        for font in ["Hiragino Sans", "Yu Gothic", "Noto Sans CJK JP"]:
            if any(font in f.name for f in matplotlib.font_manager.fontManager.ttflist):
                plt.rcParams["font.family"] = font
                break
        plt.rcParams["axes.unicode_minus"] = False

        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 7), sharex=True,
                                       gridspec_kw={"height_ratios": [3, 1]})
        ax1.plot(df.index, close, label="終値", color="#1b1b1b", linewidth=1.4)
        ax1.plot(df.index, ma25, label="MA25", linewidth=1.0)
        ax1.plot(df.index, ma75, label="MA75", linewidth=1.0)
        ax1.set_title(f"{args.ticker} 終値とMA（自前計算）")
        ax1.legend(loc="upper left"); ax1.grid(alpha=0.3)
        ax2.plot(df.index, rsi14, label="RSI(14)", color="#8e44ad", linewidth=1.0)
        ax2.axhline(70, color="r", ls="--", lw=0.7); ax2.axhline(30, color="g", ls="--", lw=0.7)
        ax2.set_ylim(0, 100); ax2.legend(loc="upper left"); ax2.grid(alpha=0.3)
        fig.tight_layout()
        out = f"{args.ticker.replace('.', '_')}_indicators.png"
        fig.savefig(out, dpi=120)
        print(f"\n保存しました: {out}")

    print("\n※指標の計算方法の解説です。買い推奨でもシグナルでもありません。投資は自己責任で。")


if __name__ == "__main__":
    main()
