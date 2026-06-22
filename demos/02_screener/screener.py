"""
screener.py  —  デモ#02: 気になる銘柄を"スコア化"して並べるスクリーナー
YouTube「Claude Code × 投資システム」教材コード（学習・研究目的）

何をするか:
    複数の銘柄を yfinance で取得し、テクニカル/出来高/モメンタムを
    0〜100点でスコア化して、強い順に並べて表示する。
    「過熱（上がりきった）銘柄は減点」する設計（高値づかみ回避の考え方）。

使い方:
    python screener.py 7203.T 6758.T 9984.T AAPL MSFT
    python screener.py --file watchlist.txt --period 1y
    python screener.py 7203.T --fundamentals    # PER/PBR/配当も付ける（やや遅い）

※本コードは「銘柄をどう評価するか」という考え方の解説用です。
  特定銘柄の売買を推奨するものでも、買い/売りシグナルを配信するものでもありません。
  出力スコアは投資助言ではありません。投資判断はご自身の責任で行ってください。
"""

import argparse
import json
import sys

import pandas as pd
import yfinance as yf

# 中立的な大型株の例（あくまでスクリーナーの動作確認用の例示）
DEFAULT_UNIVERSE = ["7203.T", "6758.T", "9984.T", "8035.T", "AAPL", "MSFT", "NVDA"]


def fetch(ticker: str, period: str) -> pd.DataFrame | None:
    """日足を取得。取れなければ None。"""
    df = yf.download(ticker, period=period, auto_adjust=True, progress=False)
    if df is None or df.empty:
        return None
    # 単一銘柄でも列が MultiIndex になることがあるので 1 階層に潰す（#01 と同じ詰まりポイント）
    if getattr(df.columns, "nlevels", 1) > 1:
        df.columns = df.columns.get_level_values(0)
    return df


def calc_rsi(close: pd.Series, period: int = 14) -> float:
    """RSI(14) の最新値。外部ライブラリ不要の素朴な実装。"""
    delta = close.diff()
    gain = delta.clip(lower=0).rolling(period).mean()
    loss = (-delta.clip(upper=0)).rolling(period).mean()
    rs = gain / loss.replace(0, pd.NA)
    rsi = 100 - 100 / (1 + rs)
    return float(rsi.iloc[-1])


def fundamentals(ticker: str) -> dict:
    """PER/PBR/配当利回りを yfinance の info から（取れなければ None 埋め）。"""
    try:
        info = yf.Ticker(ticker).info
    except Exception:
        return {"per": None, "pbr": None, "dy": None}
    dy = info.get("dividendYield")
    return {
        "per": info.get("trailingPE"),
        "pbr": info.get("priceToBook"),
        "dy": round(dy, 2) if isinstance(dy, (int, float)) else None,
    }


def analyze(ticker: str, period: str, with_fund: bool) -> dict | None:
    df = fetch(ticker, period)
    if df is None or len(df) < 60:
        print(f"  skip {ticker}: 日足が足りません（{0 if df is None else len(df)}本）", file=sys.stderr)
        return None

    close = df["Close"]
    vol = df["Volume"]
    price = float(close.iloc[-1])

    # --- テクニカル ---
    rsi = calc_rsi(close, 14)
    ma25 = close.rolling(25).mean()
    ma25_slope = float(ma25.iloc[-1] - ma25.iloc[-6])  # 直近5日のMA25の傾き
    above_ma25 = price > float(ma25.iloc[-1])

    # --- 出来高（直近5日平均 / その前20日平均）---
    vol5 = float(vol.iloc[-5:].mean())
    vol20 = float(vol.iloc[-25:-5].mean())
    vol_ratio = vol5 / vol20 if vol20 > 0 else 0.0

    # --- モメンタム ---
    ret5 = float(close.iloc[-1] / close.iloc[-6] - 1) * 100
    ret20 = float(close.iloc[-1] / close.iloc[-21] - 1) * 100
    high20 = float(df["High"].iloc[-20:].max())
    low20 = float(df["Low"].iloc[-20:].min())
    pos20 = (price - low20) / (high20 - low20) if high20 > low20 else 0.5

    # 過熱判定（テスタ哲学: 上がりきった銘柄は1週間スパンでは追わない）
    overheated = rsi > 78 or ret5 > 25
    caution = (not overheated) and (rsi > 72 or ret5 > 15)

    # ============ スコアリング（100点満点）============
    bd = {}

    # 1. テクニカル健全性（35）— 過熱は減点
    t = 0.0
    if ma25_slope > 0:
        t += 12
    if above_ma25:
        t += 6
    if 50 <= rsi <= 70:
        t += 17
    elif 45 <= rsi < 50 or 70 < rsi <= 75:
        t += 10
    elif rsi < 45:
        t += 5
    if overheated:
        t -= 14
    bd["tech"] = round(max(min(t, 35), 0), 1)

    # 2. 出来高増（30）
    if vol_ratio >= 2.0:
        v = 30
    elif vol_ratio >= 1.5:
        v = 24
    elif vol_ratio >= 1.3:
        v = 18
    elif vol_ratio >= 1.1:
        v = 11
    elif vol_ratio >= 1.0:
        v = 6
    else:
        v = 0
    bd["volume"] = float(v)

    # 3. モメンタム品質（35）— 健全な上昇の初〜中盤を高評価、過熱はゼロ
    if overheated:
        m = 0.0
    else:
        if pos20 >= 0.7:
            m = 20.0
        elif pos20 >= 0.55:
            m = 15.0
        elif pos20 >= 0.4:
            m = 10.0
        else:
            m = 5.0
        if 0 <= ret5 <= 10:
            m += 15
        elif 10 < ret5 <= 15:
            m += 8
        elif -5 <= ret5 < 0:
            m += 10
        else:
            m += 2
        m = min(m, 35)
    bd["momentum"] = float(m)

    score = round(sum(bd.values()), 1)

    out = {
        "ticker": ticker,
        "score": score,
        "breakdown": bd,
        "price": round(price, 1),
        "rsi": round(rsi, 1),
        "ma25_up": ma25_slope > 0,
        "vol_ratio": round(vol_ratio, 2),
        "ret5": round(ret5, 1),
        "ret20": round(ret20, 1),
        "pos20": round(pos20, 2),
        "state": "⚠過熱" if overheated else ("△やや過熱" if caution else "✓健全"),
        "data_as_of": str(df.index[-1].date()),
    }
    if with_fund:
        out.update(fundamentals(ticker))
    return out


def main():
    p = argparse.ArgumentParser(description="銘柄をスコア化して並べるスクリーナー（教材）")
    p.add_argument("tickers", nargs="*", help="銘柄コード（例: 7203.T AAPL）。省略時は例の大型株")
    p.add_argument("--file", help="1行1銘柄のテキストファイルから読む")
    p.add_argument("--period", default="1y", help="期間（例: 6mo, 1y, 2y）")
    p.add_argument("--fundamentals", action="store_true", help="PER/PBR/配当も付ける（やや遅い）")
    args = p.parse_args()

    tickers = list(args.tickers)
    if args.file:
        with open(args.file) as f:
            tickers += [ln.strip() for ln in f if ln.strip() and not ln.startswith("#")]
    if not tickers:
        tickers = DEFAULT_UNIVERSE

    print(f"# スクリーナー（{len(tickers)}銘柄 / 期間 {args.period}）", flush=True)
    results = []
    for i, tk in enumerate(tickers, 1):
        try:
            r = analyze(tk, args.period, args.fundamentals)
            if r:
                results.append(r)
                print(f"  [{i:2d}/{len(tickers)}] {tk:<8} score={r['score']:5.1f} {r['state']}", flush=True)
        except Exception as e:
            print(f"  [{i:2d}/{len(tickers)}] {tk} ERROR: {e}", file=sys.stderr, flush=True)

    results.sort(key=lambda r: r["score"], reverse=True)

    print("\n" + "=" * 92)
    head = f"{'順':<3}{'銘柄':<9}{'Score':>6} {'株価':>9} {'RSI':>5} {'出来高比':>7} {'ret5%':>7} {'pos20':>6}  状態"
    if args.fundamentals:
        head += "   PER   PBR  配当%"
    print(head)
    print("=" * 92)
    for rank, r in enumerate(results, 1):
        line = (f"{rank:<3}{r['ticker']:<9}{r['score']:>6.1f} {r['price']:>9.1f} {r['rsi']:>5.1f} "
                f"{r['vol_ratio']:>7.2f} {r['ret5']:>7.1f} {r['pos20']:>6.2f}  {r['state']}")
        if args.fundamentals:
            def s(v, fmt="{:.1f}"):
                return fmt.format(v) if isinstance(v, (int, float)) else "  -"
            line += f"  {s(r.get('per')):>5} {s(r.get('pbr'),'{:.2f}'):>5} {s(r.get('dy')):>5}"
        print(line)

    out = "screener_result.json"
    with open(out, "w") as f:
        json.dump({"period": args.period, "results": results}, f, ensure_ascii=False, indent=2)
    print(f"\nJSON保存: {out}")
    print("※スコアは『考え方』の例示です。買い推奨でもシグナルでもありません。投資は自己責任で。")


if __name__ == "__main__":
    main()
