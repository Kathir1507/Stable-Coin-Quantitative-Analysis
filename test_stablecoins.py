import unittest

import numpy as np
import pandas as pd

import stablecoins as sc


def series(values):
    return pd.Series(values, index=pd.date_range("2025-01-01", periods=len(values)), dtype=float)


class Metrics(unittest.TestCase):
    def test_episode_needs_real_recovery(self):
        ep = sc.episodes(series([0, -150, -80, -120, -50, 0, 200, 90]))
        self.assertEqual([(e[1], e[2]) for e in ep], [(3, False), (1, True)])

    def test_summary(self):
        t = sc.summary(pd.DataFrame({"USDT": series([10, -30, 60, 0])}))
        self.assertEqual((t.loc["USDT", "mean"], t.loc["USDT", "bias"], t.loc["USDT", "days_over_50bp"]), (25, 10, 0.25))

    def test_permutation(self):
        gap, p = sc.permutation_test([1, 2, 3, 10, 11, 12], [1, 1, 1, 0, 0, 0])
        self.assertEqual((gap, p), (-9, 0.1))  # 2 of the 20 splits are this extreme

    def test_bootstrap_brackets_the_mean(self):
        x = pd.DataFrame({"USDT": series(np.random.default_rng(0).normal(0, 10, 400))})
        lo, hi = np.percentile(sc.bootstrap_means(x, draws=300)["USDT"], [2.5, 97.5])
        self.assertTrue(lo < x["USDT"].abs().mean() < hi)

    def test_pspi_weights(self):
        self.assertAlmostEqual(sum(sc.WEIGHTS.values()), 1)
        t = pd.DataFrame({k: {"A": v} for k, v in sc.SCALES.items()})
        self.assertAlmostEqual(sc.pspi(t)["A"], 1)


class Data(unittest.TestCase):
    def setUp(self):
        self.p = sc.load_prices()

    def test_clean(self):
        self.assertTrue(set(sc.ACTIVE) <= set(self.p.columns))
        live = self.p[sc.ACTIVE]
        self.assertGreater(live.min().min(), 0.85)
        self.assertLess(live.max().max(), 1.15)

    def test_known_events(self):
        self.assertLess(self.p.loc["2023-03-11", "USDC"], 0.98)
        self.assertLess(self.p.loc["2022-05-16", "USTC"], 0.2)

    def test_common_window_is_complete(self):
        self.assertLess(sc.common_window(self.p)[sc.ACTIVE].isna().mean().max(), 0.01)


if __name__ == "__main__":
    unittest.main()
