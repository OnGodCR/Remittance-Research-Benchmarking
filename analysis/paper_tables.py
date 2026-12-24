"""Recompute every measured table in Section 4, and check it against the paper.

    .venv/bin/python -m analysis.paper_tables            # everything
    .venv/bin/python -m analysis.paper_tables --only 4.6 polygon-limit

Prints each table from the committed data, compares it with the published
figures written below, and exits with an error if any figure disagrees.

Table numbers follow docs/archive/section4_final.md. If the submitted paper numbers its
tables differently, match on the title. docs/table_map.md lists every table,
including the ones that quote other people's published work and so have nothing
to recompute here.

WHAT IT READS
    data/clean/all_runs_clean.parquet   the results
    data/raw/parts/                     runs kept out of the results by rule,
                                        which some tables quote and label
    data/near_supplementary/            the 23 Aug NEAR re-test
    data/reference/node_events.csv      when each validator went offline

The raw parts are read directly, so rebuilding the single raw file first is not
necessary.
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

import pandas as pd
import pyarrow.dataset as ds

from analysis.calibration import MAINNET_OBSERVED
from analysis.results import bootstrap_ci, per_run_metrics

REPO = Path(__file__).resolve().parent.parent
CLEAN = REPO / "data" / "clean" / "all_runs_clean.parquet"
PARTS = REPO / "data" / "raw" / "parts"
SUPPLEMENTARY = REPO / "data" / "near_supplementary"
EVENTS = REPO / "data" / "reference" / "node_events.csv"

WARMUP_SECONDS = 10.0
COLUMNS = ["run_id", "architecture", "phase", "arm", "tx_size_usd", "target_tps",
           "repeat_index", "window_seconds", "t0_wall", "invalidated",
           "succeeded", "latency_s", "gas_used", "route_hops", "schedule_lag_s"]

# --- prices, each with its source and date ---------------------------------
#: PolygonScan, 9 Aug 2026 19:42 UTC (data/reference/calibration_2026-08-09.md).
POLYGON_GWEI, POL_USD = 270.927, 0.0774
#: data/reference/mainnet_pricing.json, 12 Aug 2026 01:37 UTC.
POLYGON_GWEI_12AUG, POL_USD_12AUG = 273.507711004, 0.075258
NEAR_YOCTO_PER_GAS, NEAR_USD = 100_000_000, 1.65
#: CoinGecko, 10 Aug 2026; 1ML median fee policy, pulled the same day.
BTC_USD = 64_803.00
LN_BASE_SAT, LN_RATE = 0.449584, 0.000165

problems: list[str] = []
compared = 0


def check(label: str, got: float, published: float, tol: float) -> str:
    """Compare one figure with the paper; `tol` is half its last printed digit."""
    global compared
    compared += 1
    if abs(got - published) <= tol * 1.02:   # 2% slack for floating point
        return "ok"
    problems.append(f"{label}: data gives {got:.6g}, paper says {published:g}")
    return "MISMATCH"


def raw(phase: str, only_valid: bool = True) -> pd.DataFrame:
    """Payments of one phase from the raw parts, after the warm-up cut."""
    with (PARTS / "manifest.csv").open() as fh:
        part = next(r["part"] for r in csv.DictReader(fh) if r["phase"] == phase)
    keep = (ds.field("phase") == phase) & (ds.field("scheduled_offset") >= WARMUP_SECONDS)
    if only_valid:
        # The two whole-run rules that matter here: not flagged invalid, and
        # actually finished (ANALYSIS_PLAN.md S13, amendment 9).
        keep &= (ds.field("invalidated") == 0) & ds.field("ended_wall").is_valid()
    return (ds.dataset(PARTS / part).to_table(columns=COLUMNS, filter=keep)
            .to_pandas(self_destruct=True))


def cell(df: pd.DataFrame, tps: float, usd: float = 200.0) -> dict:
    """One configuration: means over its runs, percentiles over its payments."""
    sel = df[(df["target_tps"] == tps) & (df["tx_size_usd"] == usd)]
    runs = per_run_metrics(sel)
    lat = sel.loc[sel["succeeded"], "latency_s"]
    lo, hi = bootstrap_ci(runs["achieved_tps"].to_numpy())
    return {"n": len(runs), "tps": runs["achieved_tps"].mean(), "lo": lo, "hi": hi,
            "min": runs["achieved_tps"].min(), "max": runs["achieved_tps"].max(),
            "fail": runs["failure_pct"].mean(), "worst": runs["failure_pct"].max(),
            "p50": lat.quantile(.50), "p95": lat.quantile(.95), "p99": lat.quantile(.99),
            "gas": runs["gas_mean"].mean()}


def show(label: str, c: dict, published: dict, tol: dict | None = None) -> None:
    default = {"n": 0, "tps": .05, "lo": .05, "hi": .05, "min": .05, "max": .05,
               "fail": .005, "worst": .005, "p50": .005, "p95": .005, "p99": .005}
    verdicts = {k: check(f"{label} {k}", c[k], v, (tol or default)[k])
                for k, v in published.items()}
    bad = [k for k, v in verdicts.items() if v != "ok"]
    print(f"  {label:<34} runs {c['n']}  achieved {c['tps']:6.1f} [{c['lo']:.1f}, {c['hi']:.1f}]"
          f"  fail {c['fail']:6.2f}%  p50/p95/p99 {c['p50']:.2f}/{c['p95']:.2f}/{c['p99']:.2f}"
          f"  {'MISMATCH ' + ','.join(bad) if bad else 'ok'}")


_clean: pd.DataFrame | None = None


def clean(architecture: str, arm: str = "baseline") -> pd.DataFrame:
    global _clean
    if _clean is None:
        _clean = pd.read_parquet(CLEAN, columns=COLUMNS)
    return _clean[(_clean["architecture"] == architecture) & (_clean["arm"] == arm)]


def ladder(architecture: str, rows: list[tuple]) -> None:
    df = clean(architecture)
    for tps, ach, lo, hi, fail, p50, p95, p99, n in rows:
        show(f"$200 at {tps}/sec", cell(df, tps),
             dict(n=n, tps=ach, lo=lo, hi=hi, fail=fail, p50=p50, p95=p95, p99=p99))


# --- the tables ------------------------------------------------------------

def lightning_fees() -> None:
    df = pd.concat([raw(p) for p in ("phase-3-full-stack", "phase-3-mctest",
                                     "phase-3-sizetest", "phase-3-smoke")])
    for usd, runs, hops, fee in [(10, 28, 2.603, .0031), (200, 3, 2.571, .0523),
                                 (500, 2, 2.772, .1467)]:
        sel = df[df["tx_size_usd"] == usd]
        mean = sel.loc[sel["succeeded"], "route_hops"].mean()
        sats = usd / BTC_USD * 1e8
        got = (mean - 1) * (LN_BASE_SAT + LN_RATE * sats) / 1e8 * BTC_USD
        v = [check(f"Lightning ${usd} runs", sel["run_id"].nunique(), runs, 0),
             check(f"Lightning ${usd} hops", mean, hops, .0005),
             check(f"Lightning ${usd} fee", got, fee, .00005)]
        print(f"  ${usd:<4} runs {sel['run_id'].nunique():>2}  mean route {mean:.3f} hops  "
              f"fee ${got:.4f}  {'ok' if set(v) == {'ok'} else 'MISMATCH'}")
    lat = cell(df[df["phase"] == "phase-3-smoke"], 10)
    show("illustrative $200 at 10/sec", lat, dict(n=2, fail=1.19, p50=1.510, p95=3.555, p99=3.997))


def realism_steps() -> None:
    steps = [("multi-region, 4 processors", "phase-2-step1-pilot", 298.2, 0.00, 5.33),
             ("+ hardware matched", "step0-baseline-hw", 298.2, 0.00, 3.76),
             ("+ delay, jitter, loss", "step1-impairment", 298.2, 0.00, 8.04),
             ("+ background traffic", "step3-background", 278.0, 6.77, 14.19),
             ("+ node failures", "step4-adversarial", 191.4, 35.81, 19.51)]
    for name, phase, ach, fail, p50 in steps:
        show(name, cell(raw(phase), 300), dict(n=1, tps=ach, fail=fail, p50=p50))
    print("  (one 60-second run per step: exploratory, not results)")


def polygon_ladder() -> None:
    ladder("polygon", [
        (10, 9.9, 9.8, 10.1, 0.00, 3.19, 4.16, 4.40, 5),
        (25, 25.0, 24.9, 25.1, 0.00, 3.19, 4.17, 4.39, 5),
        (50, 50.0, 49.7, 50.2, 0.00, 3.20, 4.22, 4.46, 5),
        (100, 100.1, 99.6, 100.8, 0.00, 3.23, 4.25, 4.52, 5),
        (150, 150.3, 149.7, 150.9, 0.00, 3.31, 4.38, 4.70, 5),
        (200, 200.9, 199.7, 201.9, 0.00, 3.43, 4.77, 6.35, 5),
        (300, 270.5, 265.3, 274.6, 9.97, 10.61, 24.26, 30.49, 5)])


def polygon_limit() -> None:
    """The 300.4, 340 and 37%-of-peak figures quoted in the text of 4.2.3."""
    knee, spread = raw("phase-6-knee"), raw("phase-6-endpoints-four")
    peak = cell(spread, 300)
    show("300/sec", peak, dict(n=5, tps=300.4, min=298.3, max=302.2, fail=0.00))
    limit = None
    for tps, pub in [(320, dict(tps=320.5, min=319.0, max=322.3, fail=0.00)),
                     (340, dict(tps=337.9, min=331.5, max=340.1, fail=0.70, worst=2.61)),
                     (360, dict(tps=286.2, min=242.5, max=351.4, fail=20.44)),
                     (380, dict(tps=234.9, min=191.4, max=276.6, fail=38.27, worst=49.92))]:
        c = cell(knee, tps)
        show(f"{tps}/sec", c, dict(n=5, **pub))
        if c["tps"] >= .9 * tps and c["fail"] < 5:
            limit = tps
    print(f"  limit by the study's rule (at least 90% achieved, under 5% failed): {limit}/sec  "
          f"{check('Polygon limit', limit or 0, 340, 0)}")
    share = 100 * cell(spread, 600)["tps"] / peak["tps"]
    print(f"  throughput at 600/sec as a share of the 300/sec figure: {share:.0f}%  "
          f"{check('Polygon share of peak at 600', share, 37, .5)}")
    print("  (only the settlement checks were spread over four nodes; every payment was still")
    print("   submitted through one. 4-processor validators, so this is a floor.)")


def by_size(architecture: str, loads: tuple, rows: list[tuple], unit: float, digits: int) -> None:
    df = clean(architecture)
    ok = df[df["succeeded"]]
    for usd, f1, f2, gas in rows:
        got = [cell(df, t, usd)["fail"] for t in loads]
        # Mean over payments, not over runs: gas belongs to a payment.
        g = ok.loc[ok["tx_size_usd"] == usd, "gas_used"].mean() / unit
        v = [check(f"{architecture} ${usd} fail at {t}", x, p, .005)
             for t, x, p in zip(loads, got, (f1, f2))]
        v.append(check(f"{architecture} ${usd} gas", g, gas, .5 * 10 ** -digits))
        print(f"  ${usd:<4} fail {got[0]:.2f}% at {loads[0]}, {got[1]:.2f}% at {loads[1]}  "
              f"mean gas {g:,.{digits}f}  {'ok' if set(v) == {'ok'} else 'MISMATCH'}")


def polygon_sizes() -> None:
    by_size("polygon", (200, 300), [(10, 0, 9.79, 28610), (50, 0, 8.51, 28617),
                                    (200, 0, 9.97, 28606), (500, 0, 12.85, 28618)], 1, 0)


def near_sizes() -> None:
    by_size("near", (100, 150), [(10, .20, .17, 2.2154), (50, .21, .19, 2.2147),
                                 (200, .16, .15, 2.2159), (500, .20, 2.99, 2.2152)], 1e12, 4)


def offline_share(runs: pd.DataFrame, events: pd.DataFrame) -> tuple[int, float]:
    """(outages, share of the measured windows with a validator offline).

    Outages are paired on the wall clock, not within a run, because an outage
    can begin in one run and end in the next. Each is then cut to the 300-second
    windows, which is the only time that affects a measurement.
    """
    ev = events.merge(runs[["run_id", "t0_wall"]], on="run_id")
    ev["t"] = ev["t0_wall"] + ev["offset_s"]
    down, spans = {}, []
    for node, event, t in ev.sort_values("t")[["node_id", "event", "t"]].itertuples(index=False):
        if event == "offline":
            down[node] = t
        elif node in down:
            spans.append((down.pop(node), t))
    offline = sum(max(0.0, min(b, t0 + w) - max(a, t0)) for a, b in spans
                  for t0, w in runs[["t0_wall", "window_seconds"]].itertuples(index=False))
    return len(spans), offline / runs["window_seconds"].sum()


def node_failures(architecture: str, rows: list[tuple], share: float) -> None:
    df, base = clean(architecture, "adversarial"), clean(architecture)
    for tps, ach, lo, hi, fail, lost, p95 in rows:
        c = cell(df, tps)
        show(f"{tps}/sec with node failures", c, dict(n=5, tps=ach, lo=lo, hi=hi, fail=fail, p95=p95))
        got = 100 * (1 - c["tps"] / cell(base, tps)["tps"])
        print(f"      throughput lost {got:.1f}%  {check(f'{architecture} lost at {tps}', got, lost, .05)}")
    runs = df.drop_duplicates("run_id")
    n, got = offline_share(runs, pd.read_csv(EVENTS))
    print(f"  {n} complete outages; a validator was offline {100 * got:.1f}% of the measured time  "
          f"{check(f'{architecture} offline share', 100 * got, share, .05)}")


def polygon_failures() -> None:
    node_failures("polygon", [(100, 99.4, 98.9, 99.8, .76, .8, 17.51),
                              (200, 148.4, 129.4, 167.5, 26.11, 26.1, 43.62),
                              (300, 156.2, 117.3, 192.7, 48.03, 42.2, 51.31)], 49.2)


def near_failures() -> None:
    node_failures("near", [(100, 68.4, 39.1, 95.3, 31.72, 31.6, 55.53),
                           (150, 35.4, 3.8, 69.3, 76.36, 76.4, 57.42),
                           (200, .1, 0, .3, 99.95, 99.8, 59.75)], 50.3)
    show("150/sec, short outages", cell(clean("near", "adversarial-lowduty"), 150),
         dict(n=5, tps=47.9, lo=.6, hi=107.0, fail=67.99))
    low = clean("near", "adversarial-lowduty").drop_duplicates("run_id")
    share = 100 * offline_share(low, pd.read_csv(EVENTS))[1]
    print(f"  short outages: offline {share:.1f}% of the measured time  "
          f"{check('NEAR short-outage share', share, 15.4, .05)}")


def near_ladder() -> None:
    ladder("near", [
        (10, 9.8, 9.6, 9.9, 1.37, 11.33, 12.76, 15.38, 5),
        (25, 24.8, 24.6, 24.9, .88, 11.20, 12.33, 14.27, 5),
        (50, 49.8, 49.5, 50.1, .41, 11.29, 12.43, 14.08, 5),
        (100, 100.0, 99.3, 100.7, .16, 11.68, 13.18, 15.37, 5),
        (150, 150.1, 149.6, 150.6, .15, 12.43, 19.20, 23.25, 5),
        (200, 47.5, 26.3, 68.7, 76.30, 35.48, 57.85, 59.56, 4)])
    show("$200 at 300/sec (rule-excluded)", cell(raw("phase-4-full-stack", only_valid=False), 300),
         dict(n=5, tps=9.9, lo=8.0, hi=11.6, fail=96.69, p50=44.85, p95=58.45, p99=59.50))


def near_retest() -> None:
    """The 23 August re-test and block-time figures quoted in 4.3.2."""
    df = (ds.dataset(SUPPLEMENTARY / "c_raw.parquet")
          .to_table(columns=COLUMNS, filter=ds.field("scheduled_offset") >= WARMUP_SECONDS)
          .to_pandas())
    runs = df.drop_duplicates("run_id")
    out = int((runs["invalidated"] == 1).sum())
    print(f"  runs {len(runs)}, excluded {out}  "
          f"{check('re-test runs', len(runs), 37, 0)}, {check('re-test excluded', out, 25, 0)}")
    for ms, n, p50, p95 in [(2000, 3, 12.20, 15.07), (1200, 2, 7.18, 8.20)]:
        sel = df[(df["phase"] == f"phase-6-near-blocktime-{ms}ms") & (df["invalidated"] == 0)]
        lat = sel.loc[sel["succeeded"], "latency_s"]
        a, b = lat.quantile(.50), lat.quantile(.95)
        print(f"  {ms} ms blocks: {sel['run_id'].nunique()} runs, median {a:.2f} s, p95 {b:.2f} s  "
              f"{check(f'{ms}ms runs', sel['run_id'].nunique(), n, 0)}, "
              f"{check(f'{ms}ms p50', a, p50, .005)}, {check(f'{ms}ms p95', b, p95, .005)}")


def rule_change() -> None:
    """What the original sending-program rule would have done to the results.

    The locked plan excluded a run whose 95th-percentile sending delay passed
    250 ms. On 9 Aug 2026 that became "the delay GREW by more than 50 ms", after
    data had been seen (ANALYSIS_PLAN.md S13). This applies the original rule to
    the published dataset so a reader can see what depends on the change.
    """
    clean("polygon")                       # loads the dataset
    runs = _clean.groupby("run_id", observed=True).agg(
        architecture=("architecture", "first"), arm=("arm", "first"),
        usd=("tx_size_usd", "first"), tps=("target_tps", "first"),
        lag=("schedule_lag_s", lambda x: 1000 * x.quantile(.95)))
    out = runs[runs["lag"] > 250]
    print(f"  the original rule would exclude {len(out)} of {len(runs)} published runs  "
          f"{check('runs failing the original rule', len(out), 67, 0)}")
    for (arch, arm, tps), n in out.groupby(["architecture", "arm", "tps"], observed=True).size().items():
        total = ((runs["architecture"] == arch) & (runs["arm"] == arm) & (runs["tps"] == tps)).sum()
        print(f"      {arch:<8} {arm:<20} {tps:>4.0f}/sec  {n:>2} of {total}")
    interim = (runs["lag"] > 40).sum()
    print(f"  the interim 40 ms rule (8-9 Aug, never used for a reported result) would exclude {interim}  "
          f"{check('runs failing the interim rule', interim, 151, 0)}")
    for arch, tps, worst in [("polygon", 200, 68.4), ("near", 150, 224.5)]:
        got = runs[(runs["architecture"] == arch) & (runs["arm"] == "baseline")
                   & (runs["usd"] == 200) & (runs["tps"] == tps)]["lag"].max()
        print(f"  headline result, {arch} {tps}/sec at $200: worst run {got:.1f} ms, passes the original "
              f"and final rules, not the interim one  "
              f"{check(f'{arch} headline worst lag', got, worst, .05)}")
    # The corrected Polygon limit rests on runs outside the clean file, so check those too.
    for phase, tps, passing in [("phase-6-endpoints-four", 200, 5), ("phase-6-endpoints-four", 300, 3),
                                ("phase-6-knee", 320, 0), ("phase-6-knee", 340, 0),
                                ("phase-6-knee", 360, 0), ("phase-6-knee", 380, 0)]:
        df = raw(phase)
        df = df[(df["target_tps"] == tps) & (df["tx_size_usd"] == 200)]
        lag = 1000 * df.groupby("run_id", observed=True)["schedule_lag_s"].quantile(.95)
        ok = int((lag <= 250).sum())
        print(f"  corrected Polygon limit, {tps}/sec: {lag.min():.1f}-{lag.max():.1f} ms, "
              f"{ok} of {len(lag)} runs pass the original rule  "
              f"{check(f'corrected limit runs passing at {tps}', ok, passing, 0)}")


def costs() -> None:
    pol = clean("polygon")
    near = clean("near")
    gas_p = pol.loc[pol["succeeded"], "gas_used"]
    gas_n = near.loc[near["succeeded"], "gas_used"].mean()
    usd_p = gas_p.mean() * POLYGON_GWEI * 1e-9 * POL_USD
    usd_p12 = gas_p.mean() * POLYGON_GWEI_12AUG * 1e-9 * POL_USD_12AUG
    usd_n = gas_n * NEAR_YOCTO_PER_GAS * 1e-24 * NEAR_USD
    print(f"  Polygon Edge: mean gas {gas_p.mean():,.0f}, median {gas_p.median():,.0f}, "
          f"${usd_p:.6f} (9 Aug prices), ${usd_p12:.6f} (12 Aug prices)  "
          f"{check('Polygon mean gas', gas_p.mean(), 28613, .5)}, "
          f"{check('Polygon median gas', gas_p.median(), 27465, .5)}, "
          f"{check('Polygon cost', usd_p, .0006, .00005)}, "
          f"{check('Polygon cost 12 Aug', usd_p12, .000589, .0000005)}")
    print(f"  NEAR: mean gas {gas_n:.4e}, ${usd_n:.6f}  "
          f"{check('NEAR mean gas', gas_n / 1e12, 2.2153, .00005)}, "
          f"{check('NEAR cost', usd_n, .000366, .0000005)}")


def mainnet_ratios() -> None:
    p, n = MAINNET_OBSERVED["polygon"], MAINNET_OBSERVED["near"]
    pol, near = cell(clean("polygon"), 200)["tps"], cell(clean("near"), 150)["tps"]
    capacity = p["tps"] / p["utilisation"]
    print(f"  Polygon: {pol / p['tps']:.2f}x observed activity, {pol / capacity:.2f}x estimated "
          f"capacity ({capacity:.0f}/sec)  {check('Polygon demand ratio', pol / p['tps'], 2.52, .005)}, "
          f"{check('Polygon capacity ratio', pol / capacity, .72, .005)}")
    print(f"  NEAR: {near / n['tps']:.1f}x observed activity  "
          f"{check('NEAR demand ratio', near / n['tps'], 31.3, .05)}")


TABLES = {
    "4.3": ("Estimated Lightning routing fees", lightning_fees),
    "4.6": ("Polygon Edge as realism conditions were added", realism_steps),
    "4.7": ("Polygon Edge results by offered load", polygon_ladder),
    "polygon-limit": ("Polygon Edge with settlement checks spread (text of 4.2.3)", polygon_limit),
    "4.8": ("Polygon Edge failure rate by payment size", polygon_sizes),
    "4.9": ("Polygon Edge with one validator offline at a time", polygon_failures),
    "4.11": ("NEAR results by offered load", near_ladder),
    "near-retest": ("NEAR re-test and block time (text of 4.3.2)", near_retest),
    "4.12": ("NEAR failure rate by payment size", near_sizes),
    "4.13": ("NEAR with one validator offline at a time", near_failures),
    "rule-change": ("What the 9 August exclusion-rule change affects", rule_change),
    "costs": ("Cost per payment (4.2.6, 4.3.6 and Table 4.14)", costs),
    "4.15": ("Private-network results against mainnet activity", mainnet_ratios),
}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", nargs="+", choices=list(TABLES), default=list(TABLES))
    args = ap.parse_args()
    for key in args.only:
        title, build = TABLES[key]
        print(f"\n{'Table ' if key[0].isdigit() else ''}{key}  {title}")
        build()
    print(f"\n{compared} figures compared, {len(problems)} disagree")
    for p in problems:
        print(f"  {p}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
