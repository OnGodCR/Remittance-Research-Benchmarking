# Blockchain Remittance Scaling Architecture Benchmarking

Measuring how three blockchain scaling architectures perform as remittance rails — throughput, settlement time, and cost — under realistic load.

| | |
|---|---|
| **Sidechain** | Polygon Edge v1.3.2 |
| **Off-chain** | LND (Lightning) on `regtest` |
| **Sharding** | NEAR |

Everything runs on private networks we control, using the real production software each network runs. Public test networks were tried first and rejected: they are shared with strangers, so a slow result there might mean the architecture is slow or might mean somebody else was busy, and there is no way to tell which.

---

## Documents

| File | What it is |
|---|---|
| [COMPARISON.md](docs/results/COMPARISON.md) | **Start here.** All three networks side by side, with where every number comes from |
| [docs/table_map.md](docs/table_map.md) | Which script and data file is behind each table |
| [docs/data_dictionary.md](docs/data_dictionary.md) | What every column in the data means |

For more detail, open the folder you need:

| Folder | What is in it |
|---|---|
| [docs/results/](docs/results/) | Findings for each network: [Polygon](docs/results/POLYGON_ANALYSIS.md) and [its corrected limit](docs/results/POLYGON_RPC_BOTTLENECK.md), [NEAR](docs/results/NEAR_ANALYSIS.md) and [the detail behind it](docs/results/near_methodology/), [Lightning](docs/results/LIGHTNING_ANALYSIS.md) and [its published sources](docs/results/LIGHTNING_EVIDENCE.md) |
| [docs/methods/](docs/methods/) | How the study was run: the [analysis plan](docs/methods/ANALYSIS_PLAN.md) locked before collection, with its amendments (§13); the [methodology log](docs/methods/METHODOLOGY_LOG.md) of every decision and setting; and [the alternatives rejected](docs/methods/DECISIONS.md) |
| [docs/archive/](docs/archive/) | Superseded, kept for the record: an earlier draft of the paper's results section with its figures. **Do not quote from these** |

Documents and code refer to each other by file name alone, such as `ANALYSIS_PLAN.md`. The tables above say where each one is.

Older documents also mention nine files that have been deleted: `RESUME_HERE.md`, `PHASE1.md`, `PHASE4_HANDOFF.md`, `docs/spend_ledger.md`, `docs/near_methodology/finishing_runbook.md` and `docs/near_methodology/README.md` on 25 Oct 2026, and `PROJECT_BRIEF.md` (the original project scope), `docs/snapshot_retirement.md` and `docs/near_methodology/cost_per_transaction.md` on 24 Dec 2026. Git keeps them: `git log --all -- <file>` finds the last version.

---

## Reproduce the results

This recomputes every measured table in the paper from the individual payment records. It needs no
cloud account and costs nothing. You need Python 3.11 or newer,
[Git LFS](https://git-lfs.com) (the add-on that fetches large files), about 2 GB of free memory, and
about 9 GB of free disk space.

> **Please download the data only once.** All downloads by everybody share a 10 GB monthly
> allowance, and a full copy is 3.7 GB. Step 1 therefore skips the large files.

**1. Get the code and install**

```bash
GIT_LFS_SKIP_SMUDGE=1 git clone https://github.com/OnGodCR/Remittance-Research-Benchmarking.git
```
```bash
cd Remittance-Research-Benchmarking
```
```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-analysis.txt
```

**2. Run the quick tests** (a second; no data needed)

```bash
.venv/bin/python -m unittest discover -s tests -t .
```

**3. Download the data.** The clean file alone (0.7 GB) covers most tables:

```bash
git lfs install --local && git lfs pull --include "data/clean/*"
```
```bash
.venv/bin/python -m analysis.paper_tables --only 4.7 4.8 4.9 4.12 4.13 4.15 costs rule-change
```

For everything, fetch the rest (another 3 GB):

```bash
git lfs pull
```

**4. Recompute the results**

```bash
.venv/bin/python -m analysis.paper_tables
```
```bash
.venv/bin/python -m analysis.verify_clean
```
```bash
.venv/bin/python -m analysis.results
```

- `paper_tables` recomputes each table and compares it with the published figures. It ends with
  "0 disagree".
- `verify_clean` applies the exclusion rules to the raw data again and confirms that the result is
  the published clean file.
- `results` prints every combination of network, amount and load.

Each takes well under a minute on a laptop. None of them needs the single raw file, but
`.venv/bin/python -m analysis.rebuild_raw` puts it back together (3 GB more disk).

[docs/table_map.md](docs/table_map.md) says which script and data file is behind each table. The
same steps can be run on a clean machine from the repository's Actions tab ("Reproduce the
results").

**What this cannot do** is repeat the experiments. The blockchains were deleted when data collection
ended; the scripts and settings to build them again are in `terraform/` and `scripts/`.

---

## Where the study stands

**Data collection closed 24 Aug 2026**, by Angad's decision. Both clusters were destroyed after every byte of data was pulled into this repository.

**Spend: about $124 of a $300 budget**, estimated from machine-hours (Google gives no exact figure without a billing export). The rest of the credit expires 6 Nov 2026.

**Nothing is billing in the NEAR project**. Its nine 13 Aug disk snapshots were deleted on 25 Oct 2026, after the one unique file on them, the validator health log, was copied out (`data/near_supplementary/rescued_generator_13aug/`). The private chains themselves are gone; the per-payment records and the health log remain. The Polygon project was checked in the console the same day: no machines, disks, snapshots or reserved addresses. **Neither research project bills anything.**

**Left open at closure** (`ANALYSIS_PLAN.md` §13, amendment 17):

| Question | Status |
|---|---|
| Does NEAR's collapse at 200/sec belong to NEAR or to our program that watches each payment? | **Open.** The 47.5/sec, 76.3%-failed result is always quoted with that condition. The 150/sec result is unaffected. |
| Does a faster block timer change NEAR's waiting-time verdict? (2 s blocks: median 12.20 s; 1.2 s: 7.18 s) | **Preliminary only.** One or two tests survived, below the five-repeat minimum. |
| Does the original token contract behave like the rebuilt one? | Not run. The original is committed in `data/reference/contracts/`. |
| Polygon's limit on full-size machines | Not run. The corrected limit, 340/sec by the study's rule (320/sec is the highest load with no failures), was measured on smaller machines. |

---

## Running a new experiment (Phase 1)

This is for building a cluster and sending new payments, not for checking the results above.
Phase 1 proves the machinery records reality accurately. **It produces no data for the paper** — its runs are automatically excluded from all results.

### Before you start

```bash
brew install opentofu jq
python3.12 -m venv .venv && .venv/bin/pip install web3 py-solc-x pandas pyarrow
gcloud auth login && gcloud auth application-default login
```

### 1. Bring up the cluster

```bash
cd terraform/phase1
cp terraform.tfvars.example terraform.tfvars   # fill in project ID and your IP
tofu init && tofu apply
```

Roughly **$0.60–0.80 per hour** while running. Zero when destroyed.

### 2. Start the blockchain

```bash
./scripts/bootstrap_cluster.sh
```

Collects each validator's identity, writes the shared startup file, starts every node, and confirms blocks are actually being produced. A cluster that starts but never reaches agreement looks fine from the outside — only a rising block number proves it works.

### 3. Deploy the test dollar and prepare wallets

```bash
.venv/bin/python -m scripts.deploy_and_fund \
  --rpc-url <from bootstrap output> --chain-id 100100 \
  --funder-key $(sed -n 1p keys/funder.txt) --senders 46
```

### 4. Run the validation test

```bash
.venv/bin/python -m harness.cli run \
  --config config/phase1.json --tps 5 --window 300 --amount 200
```

Deliberately slow. The goal is confirming the pipeline records reality, not producing a number.

### 5. Export the data

```bash
.venv/bin/python -m analysis.export
```

### 6. Shut it down

```bash
cd terraform/phase1 && tofu destroy
```

**Do not skip this.** The automatic timers stop the machines but do not delete their disks, which keep billing.

---

## Cost controls

Google's budget alerts send email. **They do not stop spending**, and a paid account has no hard cap. Three things actually protect the budget:

1. **A hard shutdown timer** armed at boot on every machine, using the kernel's own scheduler — fires even if every other script crashes
2. **An idle watcher** that shuts down after 30 minutes with no benchmark running
3. **`tofu destroy`**, which is the only thing that removes the disks

The realistic way to waste money here is not an expensive experiment — it is a debugging session that ends at 2am with the cluster still up. A 7-node cluster is about $1.15/hour, so a forgotten weekend is roughly $80 against a $300–450 total budget.

---

## Checking the harness before trusting a result

```bash
.venv/bin/python -m harness.cli capacity
```

Runs the full load ramp against a backend that does nothing. Any ceiling that appears is **ours**, not a blockchain's.

This matters more than it sounds. If throughput flattens at 200 payments per second, that might be the blockchain hitting its limit — or our own program unable to send faster. Identical-looking result, opposite meaning: one is a finding, the other is a bug we published.

Measured 7 Aug 2026 on an 8-core laptop: **sustained 300/second at 1.1ms scheduling lag**, with ~600 settlements tracked concurrently. No planned load level comes close to the harness's limit.

---

## Data

| File | Contents |
|---|---|
| `data/raw/parts/` | Every payment from every run, in five files. Nothing removed. `analysis/rebuild_raw.py` joins them into `data/raw/all_runs_raw.parquet`. |
| `data/clean/all_runs_clean.parquet` | The dataset results are built from. |
| `data/clean/exclusions.log` | Every exclusion, with the rule that caused it. |
| `data/reference/node_events.csv` | When each validator went offline and came back. |
| `data/web/results.json` | Small per-test summary for the RemitBridge website, built by `analysis/build_web_summary.py`, which refuses to write it unless the published figures reproduce. |

Per-payment records, never pre-computed summaries — a question thought of later can be answered by querying rather than re-running, which matters because cloud time is the scarcest resource here.

**Nothing is ever deleted.** Excluded runs stay in the raw file, flagged, so the two files can be compared and verified against each other.

---

## Layout

```
harness/          measurement program — identical across all three architectures
  core/           arrival timing, concurrent sending, storage
  adapters/       per-architecture send/confirm logic
analysis/         cleaning, export, and the scripts that recompute the results
tests/            quick tests of the exclusion rules and calculations
contracts/        the test dollar
data/             every payment record, plus the reference prices and sources used
docs/             results, methods and archive (see Documents, above)
scripts/          cluster bootstrap, token deployment, wallet funding
terraform/        infrastructure, including the shutdown guards
```

The measurement core is shared deliberately. Everything that produces a number — timing, arrival pattern, concurrency, storage — is byte-identical for all three architectures, so the cross-architecture comparison is genuinely like-for-like. That is why Hyperledger Caliper was dropped: it only supports one of the three, and using it there would have put two different measuring instruments inside a three-way comparison.

---

## Cloud traps

Mistakes from running the machines, each of which cost real time or money. Comments in `scripts/` and `terraform/` refer to them by number.

0. **A resumed sweep restarts from the bottom of the load ladder**, not where it stopped. After two preemptions this silently produced 22 duplicate runs with identical random seeds. `analysis/export.py` now drops re-executions; check repeat counts after any resumed sweep.
1. **A spot machine being reclaimed wipes the sending program's Python environment and database.** The chain survives. Spot was still the right call: rebuilding costs ~15 minutes, while on-demand machines cost 4.5 times as much.
2. **Startup scripts re-run on every boot**, not just creation. This reset folder ownership and made validator key setup fail on reboot. Every setup script now checks whether its work is already done.
3. **The hard shutdown timer re-arms from each boot**, so a reboot silently extends the deadline.
4. **SSH is allowed only from one home IP address**, set in the `terraform.tfvars` files. It changes every few weeks; if SSH hangs, compare `curl -s https://ifconfig.me` with the file.
5. **Never nest quotes through `gcloud compute ssh --command`.** Three shell layers mangle them silently. Copy a script over and run it.
6. **Starting a background job through SSH holds the session open forever.** Use `setsid nohup ... < /dev/null &` inside a script on the remote machine.
7. **macOS `pgrep` has no `-c` flag**; the usage error looks like "zero processes". Use `pgrep -f X | wc -l`.
8. **`pkill -f <pattern>` can match your own SSH command** and kill the connection.
9. **Copying a live SQLite database needs `VACUUM INTO`**; a plain copy comes out corrupted.
10. **Data files exceed GitHub's 100 MB limit** and live in large-file storage (Git LFS): 10 GB storage and 10 GB/month download included on Free and Pro.
11. **Long commands hit a 10-minute timeout.** Run them detached and check back.
12. **Quota increases: roughly 50% steps were approved, doubling was denied.** The limit ended at 96 processors.
13. *(No longer applies: it concerned a file that has since been deleted.)*
14. **Zero-padded hours crash bash arithmetic** (`08` reads as invalid octal); use `10#` everywhere.
15. **Never attach a copy of a boot disk to a machine while it boots.** The duplicate disk label threw the next boot into emergency mode (25 minutes lost on 24 Aug).
16. **`/opt/benchmark` on the machines is owned by root**, so the sending program runs under sudo.

---

## Licence and citation

Code is under the [MIT licence](LICENSE). The data and written documents are under
[CC BY 4.0](LICENSE-DATA.md): use them for anything, but give credit. [CITATION.cff](CITATION.cff)
has the citation details, and GitHub's "Cite this repository" button formats them.
