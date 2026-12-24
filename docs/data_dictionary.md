# Data dictionary

Every data file, and what each column means. One row is one payment unless stated otherwise.

## The files

| File | Rows | What it holds |
|---|---|---|
| `data/clean/all_runs_clean.parquet` | 9,579,098 | The 293 test runs the results are built from |
| `data/raw/parts/raw-*.parquet` | 24,565,581 | Every payment ever sent, including excluded runs |
| `data/raw/parts/manifest.csv` | 33 | Which network and phase is in which raw part (`part`, `architecture`, `phase`, `rows`) |
| `data/clean/exclusions.log` | text | Every excluded run and the reason |
| `data/reference/node_events.csv` | 295 | When validators went offline and came back |
| `data/near_supplementary/ab_raw.parquet`, `c_raw.parquet` | 902,978 and 1,579,016 | NEAR re-tests of 22–23 August, before exclusions |
| `data/near_supplementary/ab_clean.parquet`, `c_clean.parquet` | 0 and 188,920 | The same after exclusions. The first is empty because no run survived |
| `data/near_supplementary/unimpaired_blocktime_raw.parquet` | 555,708 | NEAR block-time tests run without the added network delay. Not used in the paper |
| `data/web/results.json` | summary | Small per-run summary for the project website |

## Payment columns

Used by the clean file, the raw parts, and the `ab_` and `c_` NEAR files. Times ending in
`_offset` are **seconds since that run started**.

### The payment

| Column | Meaning |
|---|---|
| `run_id` | The test run the payment belongs to: network, arm, amount, load, repeat, then a random suffix |
| `seq` | Payment number within the run, from 0 |
| `scheduled_offset` | When the payment was due to be sent |
| `submitted_offset` | When it was actually sent. Empty if sending failed |
| `confirmed_offset` | When settlement was seen. Empty if it never was |
| `status` | `confirmed`, `failed`, `timeout` (not settled in 60 seconds), or `pending` (the run stopped before the outcome was known) |
| `tx_ref` | The payment's own reference: a transaction hash on Polygon and NEAR, a payment hash on Lightning. These are private networks, so public explorers will not find them |
| `amount_native` | Amount sent, as exact text. Polygon and NEAR: millionths of a dollar token (`200000000` is $200). Lightning: satoshis. `null` network: dollars |
| `gas_used` | Computation charged for. Polygon: gas. NEAR: gas, in NEAR's own much larger unit. Empty for Lightning |
| `fee_native` | Fee on **our private network**, as exact text. Polygon: wei. NEAR: yoctoNEAR (10⁻²⁴ NEAR). Lightning: thousandths of a satoshi. **Do not turn this into dollars**: we set these prices ourselves. The paper prices `gas_used` at real mainnet rates |
| `route_hops` | Lightning: channels the payment crossed. NEAR: 0 or 1 for whether the sender's and receiver's accounts sit in different shards, which **does not** show that the transfer ran across shards (`ANALYSIS_PLAN.md` §13, amendment 12.2). Empty for Polygon |
| `error` | The error message, if there was one |

### Worked out from the columns above

| Column | Meaning |
|---|---|
| `latency_s` | Settlement time in seconds: `confirmed_offset − submitted_offset` |
| `schedule_lag_s` | How late our own program sent the payment: `submitted_offset − scheduled_offset` |
| `succeeded` | True if `status` is `confirmed` **and** `latency_s` is 60 seconds or less. Use this rather than `status`: some NEAR payments settled after the deadline and count as failures |

### The run (the same on every row of a run)

| Column | Meaning |
|---|---|
| `architecture` | `polygon`, `near`, `lightning`, or `null` (a stand-in that does nothing, used to test our own program) |
| `adapter` | Which connecting code was used |
| `phase` | Which group of tests the run belongs to. `docs/table_map.md` says which phases feed which table |
| `arm` | `baseline`; `adversarial` (validators taken offline); `adversarial-lowduty` (the same with short outages) |
| `tx_size_usd` | Payment size in dollars |
| `target_tps` | Payments offered per second |
| `repeat_index` | Repeat number, from 0 |
| `window_seconds` | How long payments were sent for. 300 for all published results |
| `arrival_seed` | Random seed for the sending times. The same seed gives the same times |
| `scheduled_count` | How many payments the run was due to send |
| `t0_wall`, `ended_wall` | Start and end, in seconds since 1 January 1970 UTC. An empty `ended_wall` means the run never finished |
| `harness_version` | Version of the measuring program |
| `config_json` | Settings recorded with the run. Entries marked `backfilled` were added later from the methodology log |
| `invalidated` | 1 if the run was marked unusable, otherwise 0 |
| `invalidation_reason` | Why |

`unimpaired_blocktime_raw.parquet` holds only `run_id` to `error`.

## `node_events.csv`

One row is one validator going offline or coming back.

| Column | Meaning |
|---|---|
| `id` | Event number |
| `run_id` | The run it happened in |
| `offset_s` | Seconds since that run started. Can fall outside the run |
| `node_id` | Which validator. `validator-set` means the whole cluster |
| `event` | `offline` or `online` |
| `source` | `adversarial`: we did it on purpose. `preemption`: Google reclaimed the machine, and the run was discarded |

## Getting the published figures from the clean file

- The first 10 seconds of every run are already removed. Divide by **290 seconds**, not 300.
- Achieved throughput is the count of `succeeded` divided by 290, per run, then averaged over runs.
- Failure rate is the share of rows where `succeeded` is false.
- Settlement-time percentiles use `latency_s` of succeeded payments only.
- The full exclusion rules are at the top of `analysis/export.py`.
