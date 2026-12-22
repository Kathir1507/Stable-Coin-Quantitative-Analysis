"""Download daily stablecoin prices from Yahoo Finance to data/prices.csv (date, symbol, close)."""
import sys
from pathlib import Path

import pandas as pd
import yfinance as yf

OUT = Path(__file__).resolve().parent.parent / "data" / "prices.csv"
START = "2020-01-01"
TICKERS = {
    "USDT": "USDT-USD", "USDC": "USDC-USD", "DAI": "DAI-USD", "BUSD": "BUSD-USD", "FRAX": "FRAX-USD",
    "TUSD": "TUSD-USD", "FDUSD": "FDUSD-USD", "PYUSD": "PYUSD-USD", "USDe": "USDE29470-USD",
    "LUSD": "LUSD-USD", "USDP": "USDP-USD", "GUSD": "GUSD-USD", "USDD": "USDD-USD", "USTC": "USTC-USD",
}


def main():
    frames = []
    for symbol, ticker in TICKERS.items():
        try:
            t = yf.Ticker(ticker)
            close = t.history(start=START, auto_adjust=False)["Close"].dropna()
            name = t.info.get("name") or t.info.get("shortName")
        except Exception as err:  # yfinance raises many exception types
            print(f"{symbol}: {err}")
            continue
        if close.empty:
            print(f"{symbol}: no data for {ticker}")
            continue
        dates = close.index.tz_convert("UTC").strftime("%Y-%m-%d")
        frames.append(pd.DataFrame({"date": dates, "symbol": symbol, "close": close.round(6).to_numpy()}))
        print(f"{symbol} [{name}]: {len(close)} days, {dates[0]} to {dates[-1]}, {close.min():.4f} to {close.max():.4f}, last {close.iloc[-1]:.4f}")
    if len(frames) < 5:
        sys.exit("Too few coins downloaded. Keeping the existing file.")
    df = pd.concat(frames)
    df = df[df["date"] < pd.Timestamp.now("UTC").strftime("%Y-%m-%d")]  # today's candle is not finished
    OUT.parent.mkdir(exist_ok=True)
    df.to_csv(OUT, index=False)


if __name__ == "__main__":
    main()
