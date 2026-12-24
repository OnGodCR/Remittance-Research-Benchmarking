# NEAR (Sharding) — Results

**Status:** Data collection closed 13 August 2026. All figures below are computed
from `data/clean/all_runs_clean.parquet` by `analysis/results.py`,
`analysis/calibration.py` and `analysis/shard_scaling.py`, under the rules locked
in `ANALYSIS_PLAN.md`.

**Deployment:** nearcore 2.13.3, protocol 86, **4 shards, 8 validators** across
us-east4 / asia-south1 / asia-southeast1 / europe-west2, `n2-standard-8`
(8 vCPU / 32 GB), full realism stack — real intercontinental latency plus injected
per-region impairment, competing background traffic averaging ~88 tx/sec, NEP-141
fungible-token transfers, settlement at `FINAL`. **Consensus timing: block
production was set to 2s — nearcore's default is 600ms — because the default
could not hold consensus across four continents (see §1b). Every latency
figure below is conditional on that cadence.**

---

## 1. Headline: 150 payments per second

**Sustainable throughput at $200 = 150/sec** (pre-registered metric: achieved ≥90%
of offered AND failures <5%).

| Offered/sec | Achieved | 95% CI | Failures | p50 | p95 | p99 |
|---|---|---|---|---|---|---|
| 10 | 9.8 | [9.6, 9.9] | 1.37% | 11.33s | 12.76s | 15.38s |
| 25 | 24.8 | [24.6, 24.9] | 0.88% | 11.20s | 12.33s | 14.27s |
| 50 | 49.8 | [49.5, 50.1] | 0.41% | 11.29s | 12.43s | 14.08s |
| 100 | 100.0 | [99.3, 100.7] | 0.16% | 11.68s | 13.18s | 15.37s |
| **150** | **150.1** | **[149.6, 150.6]** | **0.15%** | 12.43s | 19.20s | 23.25s |
| 200 | 47.5 | [26.3, 68.7] | 76.30% | 35.48s | 57.85s | 59.56s |
| 300† | 9.9 | [8.0, 11.6] | 96.69% | 44.85s | 58.45s | 59.50s |

Five repeats per cell, bootstrap intervals resampled over **runs**, not payments.

† **Excluded from the clean dataset by the saturation rule (as amended 9 Aug) and
reported here from the raw dataset as sensitivity data.** All 20 runs at
300/sec completed and are internally consistent — failures 94.2–99.7% across
every run and every amount — but each exceeded the 50 ms lag-growth threshold
(measured 57–83 ms). Presenting the cell as empty would hide the strongest
single piece of evidence for the collapse. See §1b.

---

## 1b. Three disclosures that bound every number above

**(a) Block production ran at 2s, not NEAR's 600ms default.** At 600ms this
4-continent deployment could not hold consensus at all (`ShardStuck`); 2s was
the fastest stable interval, set in `scripts/deploy_near.sh`. Finality costs a
fixed number of blocks, so measured settlement scales roughly linearly with
block interval. First-order sensitivity: at a mainnet-like ~1.2s cadence the
p95 figures at ≤150/sec (12.3–19.2s) would scale to roughly 7.4–11.5s —
straddling the pre-registered 10s bar — and at 600ms to roughly 3.7–5.8s,
passing it. Throughput capacity may also rise with faster blocks. **No latency
conclusion, including the §10 decision-rule disqualification, transfers to
another cadence without the queued supplementary test.** Polygon ran at its
own default (~2s), so this is an instrument asymmetry: one chain at its
default, one slowed 3.3x to survive the geography.

**(b) Every transfer executed on ONE shard.** The transaction receiver of
every NEP-141 `ft_transfer` is the single token contract, so all 2.4M
payments executed on the shard hosting it. The previously reported "74.3%
cross-shard" compared sender and recipient home shards — a boundary that
does not lie on the execution path (the recipient's shard holds no state for
a token transfer). What is true: ~3/4 of payments paid one cross-shard
receipt hop (sender's shard → token's shard). Sharding distributed
*inclusion*, never *execution*. This withdraws the 10-shard projection (§8)
and reframes the headline: **150/sec is effectively a single-execution-shard
ceiling — and a single token contract is exactly how real stablecoin
remittances are deployed, so this is a finding about sharding-for-remittances,
not a rig defect.**

**(c) The saturation rule sits 5 ms above the knee's data.** Kept 200/sec
runs span 22.8–46.8 ms of lag growth; the two excluded sit at 51.9 and 54.3;
there is no gap in the distribution. At a 40 ms threshold, 14 of 24 raw
200/sec runs would vanish. The rule also fired on Polygon (3 runs in the
10–300 ramp, growth 0.3–45 s, caused by our pre-fix single-process client and
re-measured cleanly after the fix) — NEAR's 300/sec cells failed on every
attempt instead. Sensitivity of the knee to the rule: with the two exclusions
$200 @ 200/sec reads 47.5/sec, 76.3% failures (n=4); with them included it
reads 44.9/sec, 77.6% (n=5). **Both readings fail the sustainability bar by
an enormous margin, so no conclusion at the knee depends on the rule.**

---

## 2. NEAR collapses past its limit

> ⚠️ **The contrast with Polygon in this section was withdrawn on 19 Aug 2026**
> (`ANALYSIS_PLAN.md` §13, amendment 14.2). Polygon also collapses once pushed past its
> own limit, to 37% of its peak at 600/sec offered. NEAR's figures below stand, but
> whether the 200/sec drop belongs to NEAR or partly to our measuring program is open.

At 200/sec NEAR does not plateau: achieved throughput falls to 47.5/sec
[26.3, 68.7] while failures rise to 76.3%, and at 300/sec to 9.9/sec with
96.7% failures. The collapse is unambiguous in the failure curve —
**0.15% → 76.3% → 96.7%** across three load steps. (Individual 200/sec runs
ranged 17.1–72.0/sec, so the point comparison against the 49.8/sec figure at
50/sec should not carry weight on its own; the failure rates carry the
finding.)

| | Polygon Edge | NEAR |
|---|---|---|
| Sustainable at $200 | 200/sec | 150/sec |
| One step past the knee | 300 offered → **270.5 achieved**, 9.97% fail | 200 offered → **47.5 achieved**, 76.3% fail |
| Behaviour past the knee | ~~graceful degradation~~ withdrawn: also collapses | **congestion collapse** |

**Why this belongs in the paper's argument, not a footnote.** The scope document
identifies peak demand as *payday and holiday clustering* — predictable spikes
above the ~140–150/sec global average. A system that degrades gracefully delivers
most payments late. A system that collapses delivers almost none, precisely when
volume peaks. **For remittances the failure mode is as consequential as the
ceiling.**

### What the failures actually are

Not lost money. The errors read `reached EXECUTED, not FINAL` — payments were
accepted and executed on chain but did not reach final settlement inside the
60-second budget. NEAR degrades by becoming slow, not by dropping transactions.

Per `PROJECT_BRIEF.md` §7, past 60s a remittance has functionally failed regardless of
what the chain eventually does, so these count as failures (`ANALYSIS_PLAN.md`
§13 amendment 11).

### Settlement floor: 7.90 seconds — at a 2s block interval

The fastest settlement recorded anywhere in NEAR's baseline data is **7.90s**
(8.49s restricted to $200), median 11.83s up to 150/sec, against Polygon's
1.22s minimum and 3.82s median. The path is: inclusion on the sender's shard,
a cross-shard receipt to the token contract's shard (paid by the ~75% of
senders not homed there), then finality — each step costing blocks. **The
floor is therefore proportional to the block interval, which we set to 2s
(§1b): this figure describes NEAR under geographically-realistic consensus
timing, not NEAR at its default cadence.** Execution itself was never
distributed — every transfer ran on the token contract's shard (§1b).

---

## 3. Transaction size does not matter, and that is the expected result

| Amount | Sustainable | Achieved at 150/sec | Failures |
|---|---|---|---|
| $10 | 150/sec | 150.0 | 0.17% |
| $50 | 150/sec | 150.0 | 0.19% |
| $200 | 150/sec | 150.1 | 0.15% |
| $500 | 150/sec | 145.2 | 2.99% |

NEAR charges for computational work, not for value moved, so a $500 transfer costs
what a $10 transfer costs. **$10 collapses at 200/sec exactly as $200 does.** The
ceiling is architectural.

$500 is slightly worse at 150/sec (145.2, p95 49.23s) but still clears the bar.
With five runs and this spread it is not distinguishable from the others.

---

## 4. Cost per transaction: the cheapest of the three

**Mean gas per NEP-141 transfer: 2.214 × 10¹²**, measured over **2,423,969**
confirmed payments. Gas is architecture-determined — the same opcodes cost the
same on our chain and on mainnet — so this is the real quantity, priced with real
external rates.

At mainnet gas price 1×10⁸ yocto/gas and NEAR at $1.65 (both dated, see
`data/reference/mainnet_pricing.json`):

**$0.000365 per payment.**

| Architecture | Cost per $200 remittance | Basis |
|---|---|---|
| **NEAR** | **$0.000365** | measured gas, mainnet price |
| Polygon Edge | $0.0006 | measured gas, mainnet price |
| Lightning | $0.0523 | measured route length, 1ML fee rates |

NEAR is the cheapest measured, ~1.6× below Polygon and ~143× below Lightning.
**All three are far under the $0.10 selection threshold of `ANALYSIS_PLAN.md`
§10** — settlement cost does not discriminate between the two on-chain
architectures. That is itself a finding: **cost is not the deciding axis;
throughput and failure behaviour are.**

---

## 5. Node failures: NEAR is far more fragile than Polygon

Three load levels × $200 × 5 repeats, one validator offline at a time, 15–45s
down, 20–60s between — **the identical fault schedule Polygon received**.

| Offered | Baseline | With node failures | Capacity lost |
|---|---|---|---|
| 100/sec | 100.0/sec, 0.16% fail | 68.4/sec [39.1, 95.3], 31.7% fail | **32%** |
| 150/sec | 150.1/sec, 0.15% fail | 35.4/sec [3.8, 69.3], 76.4% fail | **76%** |
| 200/sec | 47.5/sec, 76.3% fail | 0.1/sec [0.0, 0.3], 99.9% fail | **100%** |

At its own knee, **NEAR loses three quarters of its capacity** to intermittent
loss of a single validator. Polygon at its knee lost 26%.

**The intervals are very wide** — [3.8, 69.3] at 150/sec — because outage timing
is random and a single run could land anywhere in that range. Report the range,
never the mean alone.

### The structural reason, which must travel with the number

8 validators over 4 shards is **exactly 2 per shard, the minimum this study's design allowed** (NEAR's own protocol minimum is 1). One
validator offline does not remove an eighth of the network; it **halves the
affected shard's producers**, and NEAR needs chunks from every shard to finalise
anything. Polygon kept 3 of 4 validators.

This is a **quota artefact of our cluster, not a property of sharding**. It must
be stated wherever the comparison appears. Full asymmetry analysis:
`docs/results/near_methodology/adversarial_arm.md`.

### Calibration against real NEAR

| | Our arm | NEAR mainnet | Ratio |
|---|---|---|---|
| Validators removed | 1 of 8 = 12.5% | 1 of 422 = 0.24% | ~53× more hostile |
| Affected shard's producers removed | 1 of 2 = 50% | 1 of 10 = 10% | ~5× more hostile |
| Time offline | 50.3% (planned ~43%) | ~0.1% target | ~500× more downtime |

**This measures sensitivity to validator loss, not mainnet behaviour.**

---

## 6. Exploratory: damage does *not* scale with how often validators drop

Designed **after** seeing §5, therefore exploratory (`ANALYSIS_PLAN.md` §4) and
recorded under a separate arm label so it can never pool with the pre-registered
15. Same 150/sec, same amount, same everything — only outage *frequency* changed.

| | Downtime | n | Achieved | 95% CI | Failures |
|---|---|---|---|---|---|
| No outages | 0% | 5 | 150.1/sec | [149.6, 150.6] | 0.1% |
| Pre-registered arm | 43% | 5 | 35.4/sec | [3.8, 69.3] | 76.4% |
| Exploratory | **4%** | 5 | **47.9/sec** | [0.6, 107.0] | 68.0% |

**Cutting downtime more than tenfold did not produce a distinguishable
improvement.** The intervals overlap almost completely. Two readings, and the
honest one is the weaker:

1. **What can be said:** this experiment could not detect a benefit from reducing
   outage frequency by 10×. With n=5 and intervals this wide it had little power
   to detect one.
2. **What cannot be said:** that damage is provably independent of downtime. The
   data is consistent with that, and also with a real but modest effect.

**The consequence for calibration is the useful part.** The intended argument —
measure two downtime levels, establish a scaling relationship, extrapolate toward
mainnet's 0.1% — **does not survive**. There is no measured relationship to
extrapolate along. Any claim about NEAR's real-world behaviour under validator
failure must rest on the §5 hostility ratios as *bounds*, stated as bounds.

**A plausible mechanism, offered as hypothesis only:** the chain did not recover
between runs. Minutes after all outages ceased, validators were still ~120 blocks
behind the tip. If damage is cumulative rather than rate-dependent, brief rare
interruptions would reach the same degraded state as frequent long ones. **Not
established** — it would need a designed experiment with recovery intervals.

**Limitation:** this block ran ~2 minutes after the pre-registered arm, on a chain
recovering from it. Its first run was clean (149.3/sec), so recovery had occurred,
but it is not a fully independent test.

---

## 7. Calibration against mainnet

**Demand ratio = 31.3×.** We sustain 31× what NEAR mainnet currently carries
(4.8 tx/sec, measured 12 Aug 2026). This is about **workload realism** — our test
loads far exceed real NEAR activity — not capability.

**Capability gap: NOT REPORTED, deliberately.** It would be our throughput divided
by mainnet capacity, and capacity has to be derived from block utilisation. NEAR
mainnet's blocks were **0.04% full**, so the derivation multiplies an 8-block
sample by ~2,500× to reach "12,000 tx/sec". That amplifies sampling error by the
same factor and describes how idle NEAR is rather than what it can do.
`analysis/calibration.py` refuses to print it below 5% utilisation.

**Polygon is unaffected** (28.5% full, multiplier ~3.5): demand ratio 2.52×,
capability gap 0.719×.

---

## 8. The 10-shard projection — WITHDRAWN

An earlier version of this section projected **372/sec at mainnet's 10 shards**
by treating 150/sec as the output of 4 execution shards. **That projection is
withdrawn.** Every payment in this workload executes on the single shard
hosting the token contract (§1b), so the measured ceiling is a
single-execution-shard figure and shard count cannot scale it.

What replaces it is a sharper finding: **for a single-contract stablecoin
workload — the dominant real-world remittance pattern — NEAR's sharding
provides no execution-throughput scaling at any shard count.** Distributing
the workload across several token contracts could recover scaling, at the cost
of fragmenting liquidity; measuring that is a queued supplementary test.

## 9. What this arm supports, and what it does not

**Supported:**
- NEAR sustains 150 payments/sec at $200 under the full realism stack, at a
  2s block interval, with all execution on one shard (§1b).
- **⚠️ WITHDRAWN 23 Aug 2026** — this list previously read "the ceiling is
  NEAR's, not the instrument's", citing the null-backend validation. That test
  proves the *scheduler* holds 300/sec; its fake backend makes no network calls,
  so it says nothing about the *watcher*, which on NEAR asks about every waiting
  payment five times a second. Under correctly applied impairment on 23 Aug,
  **every one of 24 excluded runs was excluded for our own program falling
  behind (0.32–0.74s against a 50 ms limit), and none for the chain** — the
  watcher saturates before the chain does. The 150/sec figure stands on its own
  rule-clean runs; the attribution of the 200–300/sec behaviour is open
  (`docs/results/near_methodology/generator_is_not_the_ceiling.md`).
- **⚠️ WITHDRAWN by amendment 14.2** — this list previously read "past its knee
  NEAR collapses rather than degrades, unlike Polygon". Polygon's ramp had
  simply never been pushed past its own knee; when it was, Polygon also falls to
  roughly a third of peak.
- Cost per payment $0.000365, the lowest of the three architectures.
- Sensitivity to validator loss at 2 producers per shard: 76% of capacity lost at
  the knee.

**Not supported:**
- Any prediction of NEAR mainnet throughput. The §8 projection is withdrawn:
  the workload executes on a single shard, so shard-count scaling has no
  measured support.
- Any prediction of mainnet behaviour under validator failure. See §5 and §6.
- A capability gap against mainnet capacity. See §7.
- Sharding as a general architecture — this is **one implementation, at 4 of its
  10 mainnet shards, with the minimum validators per shard.**
