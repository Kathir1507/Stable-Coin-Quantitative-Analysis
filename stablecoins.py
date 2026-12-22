"""Peg stability metrics for US dollar stablecoins. Deviations are in basis points (1 bp = $0.0001)."""
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent / "data" / "prices.csv"
LAUNCH_DAYS = 30      # early quotes are unreliable (PYUSD's first is $11,492), so drop them for every coin
DEPEG, RECOVERED = 100, 50  # an episode starts above 100 bp and ends at or below 50 bp

# symbol: (name, backing, status). Only active coins are ranked.
COINS = {
    "USDT": ("Tether", "Fiat", "active"),
    "USDC": ("USD Coin", "Fiat", "active"),
    "FDUSD": ("First Digital USD", "Fiat", "active"),
    "PYUSD": ("PayPal USD", "Fiat", "active"),
    "TUSD": ("TrueUSD", "Fiat", "active"),
    "USDP": ("Pax Dollar", "Fiat", "active"),
    "GUSD": ("Gemini Dollar", "Fiat", "active"),
    "DAI": ("Dai", "Crypto or synthetic", "active"),
    "LUSD": ("Liquity USD", "Crypto or synthetic", "active"),
    "USDD": ("USDD", "Crypto or synthetic", "active"),
    "USDe": ("Ethena USDe", "Crypto or synthetic", "active"),
    "FRAX": ("Legacy Frax Dollar", "Hybrid", "legacy"),
    "BUSD": ("Binance USD", "Fiat", "wound down"),
    "USTC": ("TerraClassicUSD", "Algorithmic", "failed"),
}
ACTIVE = [s for s, c in COINS.items() if c[2] == "active"]

# PSPI: weighted sum of four measures, each divided by a scale so that they are comparable.
WEIGHTS = {"mean": 0.4, "recovery": 0.3, "worst": 0.2, "std": 0.1}
SCALES = {"mean": 100, "recovery": 30, "worst": 500, "std": 100}


def load_prices(path=DATA):
    """Daily closes, one column per coin, without each coin's launch period."""
    wide = pd.read_csv(path, parse_dates=["date"]).pivot(index="date", columns="symbol", values="close").asfreq("D")
    for s in wide:
        wide.loc[: wide[s].first_valid_index() + pd.Timedelta(days=LAUNCH_DAYS - 1), s] = np.nan
    return wide[[s for s in COINS if s in wide]]


def deviations(prices):
    return (prices - 1) * 1e4


def common_window(prices, coins=ACTIVE):
    """Rows from the first day on which every coin trades, so all are judged on the same days."""
    return prices.loc[max(prices[s].first_valid_index() for s in coins):]


def episodes(dev):
    """[(start, days, still_open)] for each spell off the peg. Open spells are counted to the last day."""
    out, start, x = [], None, dev.dropna()
    for day, d in x.abs().items():
        if start is None and d > DEPEG:
            start = day
        elif start is not None and d <= RECOVERED:
            out.append((start, (day - start).days, False))
            start = None
    if start is not None:
        out.append((start, (x.index[-1] - start).days, True))
    return out


def summary(dev):
    rows = {}
    for s in dev:
        x, ep = dev[s].dropna(), episodes(dev[s])
        rows[s] = {
            "backing": COINS[s][1], "mean": x.abs().mean(), "bias": x.mean(), "std": x.std(),
            "days_over_50bp": (x.abs() > 50).mean(), "lowest": x.min(), "highest": x.max(), "worst": x.abs().max(),
            "episodes": len(ep), "recovery": np.mean([e[1] for e in ep]) if ep else 0.0,
        }
    return pd.DataFrame(rows).T.infer_objects()


def pspi(table, weights=WEIGHTS):
    return sum(w * table[k].astype(float) / SCALES[k] for k, w in weights.items())


def rank_range(table, draws=5000, seed=1):
    """How far each coin's PSPI rank moves when the four weights are drawn at random."""
    w = np.random.default_rng(seed).dirichlet(np.ones(4), draws)
    parts = np.column_stack([table[k].astype(float) / SCALES[k] for k in WEIGHTS])
    ranks = (w @ parts.T).argsort(axis=1).argsort(axis=1) + 1
    return pd.DataFrame({"pspi": pspi(table), "rank": pspi(table).rank().astype(int),
                         "low": np.percentile(ranks, 5, axis=0), "high": np.percentile(ranks, 95, axis=0)}, index=table.index)


def bootstrap_means(dev, block=30, draws=2000, seed=1):
    """Mean absolute deviation in resampled histories. Whole 30-day blocks keep the autocorrelation,
    and all coins share the same blocks, so their differences are valid too."""
    x = dev.abs().to_numpy()
    n, rng = len(x), np.random.default_rng(seed)
    starts = rng.integers(0, n - block + 1, (draws, -(-n // block)))
    idx = (starts[:, :, None] + np.arange(block)).reshape(draws, -1)[:, :n]
    return pd.DataFrame(np.array([np.nanmean(x[i], axis=0) for i in idx]), columns=dev.columns)


def permutation_test(values, is_a):
    """Exact two-sided test of a difference in group means, with one value per coin."""
    v, a = np.asarray(values, float), np.asarray(is_a, bool)
    gap = lambda chosen: v[list(chosen)].mean() - np.delete(v, list(chosen)).mean()
    observed = gap(np.flatnonzero(a))
    every = [gap(c) for c in combinations(range(len(v)), int(a.sum()))]
    return observed, float(np.mean(np.abs(every) >= abs(observed) - 1e-9))
