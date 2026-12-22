# Stablecoin peg stability

Which US dollar stablecoins actually hold $1? This project compares 14 of them using daily prices from January 2020 to December 2026.

**[Open the notebook](stablecoin_analysis.ipynb)** to see the full analysis with its results.

## Findings

![Average distance from $1 for 11 coins. USDC is lowest at 1.3 basis points and LUSD highest at 47.6.](figures/ranking.png)

1. **USDC and DAI were the steadiest** of 11 active coins between March 2024 and December 2026. USDC closed 1.3 basis points from $1 on average, and DAI 2.0. USDT averaged 5.0.
2. **Calm is not safety.** USDC ranks first now, but closed 2.85% below its peg in March 2023, when Silicon Valley Bank failed with part of its reserves.
3. **Risk spreads through reserves.** DAI, partly backed by USDC, fell with it. Their daily moves had a correlation of 0.90 across 2022 and 2023, and 0.29 without the six days around that failure.
4. **There is no solid evidence that fiat-backed coins are steadier.** The gap between the groups could easily be chance (p = 0.34), and it disappears without one coin, LUSD.

![USDC and DAI closing about 2.8% and 2.6% below $1 on 11 March 2023, while USDT closed 0.8% above.](figures/svb.png)

## Method

- **Same days for every coin.** The ranking starts when the newest coin had 30 days of trading. Older coins are not marked down for having lived through 2020.
- **Launch prices removed.** Yahoo's first PYUSD price is $11,492. The first 30 days are dropped for every coin.
- **Honest uncertainty.** Intervals come from a bootstrap of 30-day blocks, because bad days cluster.
- **Weights tested.** The Price Stability Performance Index (PSPI) combines four measures. Its weights are replaced 5,000 times with random ones to see whether the ranking survives.
- **One coin, one observation.** The backing test is an exact permutation test on 11 coins. Treating daily prices as independent would give a falsely tiny p-value.

BUSD (wound down), legacy FRAX and Terra's USTC (failed) are in the data but not in the ranking.

## Limits

- Daily closes miss the worst prices within a day.
- Yahoo Finance prices are averages across exchanges, and thinly traded coins such as LUSD and GUSD have noisy quotes.
- The ranking only covers coins that survived, and its window contains no major crisis.
- Peg stability is not credit risk. Reserve quality and redemption rights are not measured.

## Run it

```bash
pip install -r requirements.txt
```

```bash
jupyter notebook stablecoin_analysis.ipynb
```

```bash
python -m unittest
```

| File | Purpose |
|---|---|
| `stablecoin_analysis.ipynb` | The analysis, with charts and results |
| `stablecoins.py` | Coin list and all metrics |
| `test_stablecoins.py` | Tests for the metrics and the data |
| `data/prices.csv` | Daily closing prices from Yahoo Finance |
| `scripts/fetch_prices.py` | Downloads the prices again |

To refresh the prices, run the **Update prices** workflow in the Actions tab. Then rerun the notebook and check that the written findings still match.

Prices come from Yahoo Finance through yfinance, which is unofficial and meant for personal and research use. Built with Claude Code as an AI coding assistant. Not investment advice.
