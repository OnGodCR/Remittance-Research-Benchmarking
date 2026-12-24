"""Each exclusion rule, checked on small made-up runs where the answer is known."""
import unittest

import pandas as pd

from analysis.export import clean

NO_EVENTS = pd.DataFrame(columns=["run_id", "event", "source"])


def run(run_id, *, phase="phase-2-full-stack", arm="baseline", tps=100.0, repeat=0,
        t0=0.0, ended=310.0, invalidated=0, offsets=(5.0, 10.0, 20.0)):
    return pd.DataFrame({
        "run_id": run_id, "phase": phase, "arm": arm, "tx_size_usd": 200.0,
        "target_tps": tps, "repeat_index": repeat, "t0_wall": t0, "ended_wall": ended,
        "invalidated": invalidated,
        "invalidation_reason": "fell behind" if invalidated else None,
        "scheduled_offset": list(offsets)})


def apply(*runs, events=NO_EVENTS):
    kept, log = clean(pd.concat(runs, ignore_index=True), events)
    return set(kept["run_id"]), kept, [item.rule for item in log]


class ExclusionRules(unittest.TestCase):
    def test_ordinary_run_is_kept(self):
        kept, _, _ = apply(run("good"))
        self.assertEqual(kept, {"good"})

    def test_pipeline_check_phases_are_dropped(self):
        kept, _, rules = apply(run("good"), run("check", phase="phase-1"))
        self.assertEqual(kept, {"good"})
        self.assertIn("non-result phase", rules)

    def test_flagged_run_is_dropped(self):
        kept, _, rules = apply(run("good"), run("behind", repeat=1, invalidated=1))
        self.assertEqual(kept, {"good"})
        self.assertIn("harness flagged invalid", rules)

    def test_unfinished_run_is_dropped_and_its_rerun_kept(self):
        # The case that prompted the rule: the cut-off run came first, so
        # without it the "keep the first execution" rule would pick that one.
        kept, _, rules = apply(run("cut-off", t0=0, ended=None), run("rerun", t0=1000))
        self.assertEqual(kept, {"rerun"})
        self.assertIn("run never completed", rules)

    def test_first_of_two_identical_runs_is_kept(self):
        kept, _, rules = apply(run("second", t0=1000), run("first", t0=0))
        self.assertEqual(kept, {"first"})
        self.assertIn("re-execution of a completed configuration", rules)

    def test_repeats_are_not_mistaken_for_duplicates(self):
        kept, _, _ = apply(*[run(f"r{i}", repeat=i) for i in range(5)])
        self.assertEqual(len(kept), 5)

    def test_reclaimed_machine_drops_the_run(self):
        events = pd.DataFrame([("hit", "offline", "preemption")],
                              columns=["run_id", "event", "source"])
        kept, _, rules = apply(run("good"), run("hit", repeat=1), events=events)
        self.assertEqual(kept, {"good"})
        self.assertIn("spot preemption", rules)

    def test_deliberate_outage_is_allowed_only_in_the_node_failure_runs(self):
        events = pd.DataFrame([("clean-run", "offline", "adversarial"),
                               ("failure-run", "offline", "adversarial")],
                              columns=["run_id", "event", "source"])
        kept, _, _ = apply(run("clean-run"), run("failure-run", arm="adversarial"),
                           events=events)
        self.assertEqual(kept, {"failure-run"})

    def test_warm_up_cut_keeps_a_payment_scheduled_at_exactly_ten_seconds(self):
        _, kept, _ = apply(run("good", offsets=(0.0, 9.999, 10.0, 299.0)))
        self.assertEqual(list(kept["scheduled_offset"]), [10.0, 299.0])


if __name__ == "__main__":
    unittest.main()
