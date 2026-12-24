"""The calculations behind the tables, checked against answers worked out by hand."""
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from analysis.export import load
from analysis.paper_tables import offline_share
from analysis.results import aggregate, bootstrap_ci, per_run_metrics, sustainable
from harness.core.arrival import poisson_schedule, summarize_lag
from harness.core.storage import RunConfig, Store


def payments(ok, failed, tps=10.0, run_id="r", latency=2.0):
    n = ok + failed
    return pd.DataFrame({
        "run_id": run_id, "architecture": "polygon", "arm": "baseline",
        "tx_size_usd": 200.0, "target_tps": tps, "repeat_index": 0,
        "window_seconds": 300.0, "succeeded": [True] * ok + [False] * failed,
        "latency_s": [latency] * ok + [np.nan] * failed,
        "gas_used": 28000.0, "route_hops": np.nan})


class Throughput(unittest.TestCase):
    def test_only_successes_count_and_the_window_is_290_seconds(self):
        r = per_run_metrics(payments(ok=2900, failed=100)).iloc[0]
        self.assertAlmostEqual(r["achieved_tps"], 10.0)
        self.assertAlmostEqual(r["failure_pct"], 100 * 100 / 3000)


class SustainableRule(unittest.TestCase):
    def limit(self, *cells):
        df = pd.concat([payments(ok, bad, tps, f"r{tps}") for tps, ok, bad in cells])
        return sustainable(aggregate(per_run_metrics(df)), "polygon", "baseline", 200.0)

    def test_highest_load_passing_both_tests_wins(self):
        self.assertEqual(self.limit((10, 2900, 0), (20, 5800, 0)), 20)

    def test_five_percent_failures_is_too_many(self):
        self.assertEqual(self.limit((10, 2900, 0), (20, 5700, 300)), 10)

    def test_below_ninety_percent_achieved_fails(self):
        self.assertEqual(self.limit((10, 2900, 0), (20, 5200, 0)), 10)


class Interval(unittest.TestCase):
    def test_same_data_gives_the_same_interval(self):
        v = np.array([17.1, 40.0, 55.0, 72.0])
        self.assertEqual(bootstrap_ci(v), bootstrap_ci(v))

    def test_interval_surrounds_the_mean_and_stays_inside_the_range(self):
        v = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
        lo, hi = bootstrap_ci(v)
        self.assertTrue(1.0 <= lo < 3.0 < hi <= 5.0)


class SendingProgram(unittest.TestCase):
    schedule = [i * 0.1 for i in range(1000)]

    def test_steady_lag_is_allowed(self):
        self.assertFalse(summarize_lag(self.schedule, [s + .5 for s in self.schedule]).saturated)

    def test_lag_growing_past_fifty_milliseconds_is_not(self):
        late = [s + .1 * s / 100 for s in self.schedule]
        self.assertTrue(summarize_lag(self.schedule, late).saturated)

    def test_arrivals_repeat_for_a_seed_and_average_the_requested_rate(self):
        a = poisson_schedule(100, 300, seed=1)
        self.assertEqual(a, poisson_schedule(100, 300, seed=1))
        self.assertNotEqual(a, poisson_schedule(100, 300, seed=2))
        self.assertAlmostEqual(len(a) / 300, 100, delta=3)


class SixtySecondBudget(unittest.TestCase):
    def test_a_payment_settling_after_sixty_seconds_is_a_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "t.sqlite"
            store = Store(db)
            rid = store.start_run(RunConfig("near", "near", 200, 10, 300), 3)
            store.conn.executemany(
                "INSERT INTO transactions (run_id, seq, scheduled_offset, submitted_offset,"
                " confirmed_offset, status) VALUES (?,?,20,20,?,?)",
                [(rid, 0, 80.0, "confirmed"), (rid, 1, 80.1, "confirmed"),
                 (rid, 2, None, "timeout")])
            store.end_run(rid)
            store.conn.close()
            raw, _ = load(db)
        self.assertEqual(list(raw.sort_values("seq")["succeeded"]), [True, False, False])


class OfflineShare(unittest.TestCase):
    def test_outage_across_two_runs_counts_only_inside_the_windows(self):
        runs = pd.DataFrame({"run_id": ["a", "b"], "t0_wall": [0.0, 400.0],
                             "window_seconds": [300.0, 300.0]})
        # Down from second 270 of the first run to second 30 of the second.
        events = pd.DataFrame({"run_id": ["a", "b"], "offset_s": [270.0, 30.0],
                               "node_id": "validator-1", "event": ["offline", "online"]})
        n, share = offline_share(runs, events)
        self.assertEqual(n, 1)
        self.assertAlmostEqual(share, 60 / 600)


if __name__ == "__main__":
    unittest.main()
