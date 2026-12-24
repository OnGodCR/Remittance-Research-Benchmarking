"""Check that the cleaned dataset is what the exclusion rules give on the raw one.

    .venv/bin/python -m analysis.verify_clean

The cleaned file was produced by analysis/export.py from a working database that
is too large to publish. This applies the same rules -- the same function, not a
copy -- to the published raw parts and confirms the result matches the published
cleaned file run by run: same runs kept, same number of payments, same number
that succeeded, same total settlement time.

One phase is read at a time to keep memory use low. That gives the same answer
as cleaning everything together, because no rule compares runs across phases.
"""
from __future__ import annotations

import csv
import sys

import pandas as pd
import pyarrow.dataset as ds

from analysis.export import NON_RESULT_PHASES, clean
from analysis.paper_tables import CLEAN, EVENTS, PARTS

COLUMNS = ["run_id", "phase", "arm", "tx_size_usd", "target_tps", "repeat_index",
           "t0_wall", "ended_wall", "invalidated", "invalidation_reason",
           "scheduled_offset", "succeeded", "latency_s"]


def summary(df: pd.DataFrame) -> pd.DataFrame:
    settled = df["latency_s"].where(df["succeeded"])
    return (df.assign(settled=settled).groupby("run_id", observed=True)
            .agg(payments=("succeeded", "size"), succeeded=("succeeded", "sum"),
                 seconds=("settled", "sum")))


def main() -> int:
    events = pd.read_csv(EVENTS)
    with (PARTS / "manifest.csv").open() as fh:
        phases = [(r["part"], r["phase"]) for r in csv.DictReader(fh)]

    kept, rules = [], {}
    for part, phase in phases:
        if phase in NON_RESULT_PHASES:
            continue      # rule 1 drops the whole phase; nothing to compare
        raw = (ds.dataset(PARTS / part)
               .to_table(columns=COLUMNS, filter=ds.field("phase") == phase)
               .to_pandas(self_destruct=True))
        cleaned, log = clean(raw, events)
        kept.append(summary(cleaned))
        for item in log:
            rules[item.rule] = rules.get(item.rule, 0) + item.count
        print(f"  {phase:<30} {raw['run_id'].nunique():>4} runs in, "
              f"{cleaned['run_id'].nunique():>4} kept")
        del raw, cleaned

    ours = pd.concat(kept).sort_index()
    published = summary(pd.read_parquet(
        CLEAN, columns=["run_id", "succeeded", "latency_s"])).sort_index()
    ours.index, published.index = ours.index.astype(str), published.index.astype(str)

    print("\n  removed, by rule (runs, except the warm-up rule, which counts payments):")
    for rule, count in rules.items():
        print(f"    {rule:<44} {count:>9,}")
    print(f"\n  rules applied to raw : {len(ours)} runs, {ours['payments'].sum():,} payments")
    print(f"  published clean file : {len(published)} runs, {published['payments'].sum():,} payments")

    if set(ours.index) != set(published.index):
        print("  *** different runs kept ***")
        print("  only from raw  :", sorted(set(ours.index) - set(published.index))[:10])
        print("  only published :", sorted(set(published.index) - set(ours.index))[:10])
        return 1
    published = published.loc[ours.index]
    same = ((ours["payments"] == published["payments"])
            & (ours["succeeded"] == published["succeeded"])
            & ((ours["seconds"] - published["seconds"]).abs() < 1e-3))
    if not same.all():
        print(f"  *** {int((~same).sum())} runs differ ***")
        print(ours[~same].join(published[~same], rsuffix="_published").head(10).to_string())
        return 1
    print("  every run matches")
    return 0


if __name__ == "__main__":
    sys.exit(main())
