# Blockchain Remittance Scaling Architecture Benchmarking

Sending money to family in another country still costs about 6% on average, and it can take days to
arrive. Blockchains could in theory do the middle part of that trip in seconds for a fraction of a
cent, but the original ones (like Bitcoin) can only handle a handful of payments per second. There
are several ways to make a blockchain handle more payments, and this study tests three of them to see
which one fits remittances best. A remittance here means a small, frequent transfer, usually around
$200, sent by someone working abroad.

This repository holds everything behind the paper: the program that sent the test payments, the
settings of every network, a record of every single payment, and the scripts that turn those records
into the tables in the paper.

| Way of scaling | What it does | What was used to test it |
|---|---|---|
| **Sidechain** | Moves payments onto a separate, faster blockchain | Polygon Edge v1.3.2, on private servers |
| **Sharding** | Splits one network into smaller groups (shards) that work at the same time | NEAR, on private servers |
| **Off-chain** | Two parties open a channel and pay each other directly, and the blockchain only sees the start and the end | The Lightning Network, using published measurements of the real network |

Polygon Edge and NEAR were tested on private networks spread over four regions of Google Cloud
(Virginia, Mumbai, Singapore and London), running real production software. Public
test networks were tried first and rejected. They are shared with strangers, so a slow result there
could mean that the architecture is slow, or it could just mean that somebody else was busy at the
time, and there is no way to tell which.

Lightning is the exception. A private Lightning network was built, but it had about 620 times fewer
channels than the real one, so it could not behave like the real one. Its evidence comes from
published studies instead.

**The short version of the results:** Polygon Edge kept up with 200 payments per second at $200, with
no failures. NEAR kept up with 150. Lightning could not be ranked, because nobody has published the
measurements that the ranking needs. The full comparison is in
[COMPARISON.md](docs/results/COMPARISON.md).

---

## Documents

If you only read one document, read [COMPARISON.md](docs/results/COMPARISON.md). If you want to know
which rules the study followed, go to the [rules folder](docs/rules/), which has its own section
below. Everything else is here for anyone who wants to check the details.

| File | What it is |
|---|---|
| [COMPARISON.md](docs/results/COMPARISON.md) | **Start here.** All three networks side by side, along with where every number comes from |
| [table_map.md](docs/table_map.md) | Which script and which data file is behind each table in the paper |
| [data_dictionary.md](docs/data_dictionary.md) | What every column in the data files means |

The rest is sorted into folders:

| Folder | What is in it |
|---|---|
| [docs/results/](docs/results/) | The findings for each network: [Polygon Edge](docs/results/POLYGON_ANALYSIS.md) and [its corrected limit](docs/results/POLYGON_RPC_BOTTLENECK.md), [NEAR](docs/results/NEAR_ANALYSIS.md) and [the detail behind it](docs/results/near_methodology/), and [Lightning](docs/results/LIGHTNING_ANALYSIS.md) and [its published sources](docs/results/LIGHTNING_EVIDENCE.md) |
| [docs/rules/](docs/rules/) | The rules the study follows, in three files (see the next section) |
| [docs/methods/](docs/methods/) | How the study was run: the [methodology log](docs/methods/METHODOLOGY_LOG.md), which is a dated diary of every setting and correction, and [the alternatives that were rejected](docs/methods/DECISIONS.md). These are working records, so they are more technical than the rest |
| [docs/archive/](docs/archive/) | Old drafts of the paper's results section, kept for the record. **Please do not quote from these** |

Documents and code usually refer to each other by file name alone, and the tables above say where
each one is. There is one exception. Many of them mention `ANALYSIS_PLAN.md`, which was split in two
on 24 December 2026. Sections 1 to 12 are now
[1_PRE_REGISTERED_RULES.md](docs/rules/1_PRE_REGISTERED_RULES.md), and section 13 is now
[2_AMENDMENT_LOG.md](docs/rules/2_AMENDMENT_LOG.md). The section numbers did not change.

Older documents also mention a few files that no longer exist: `RESUME_HERE.md`, `PHASE1.md`,
`PHASE4_HANDOFF.md`, `PROJECT_BRIEF.md`, `docs/spend_ledger.md`, `docs/snapshot_retirement.md`, and
three from the old `docs/near_methodology/` folder (`finishing_runbook.md`, `cost_per_transaction.md`
and `README.md`). These were working notes and an outdated project plan. Every rule, setting and
result in them that still matters was moved into the documents above.

---

## The rules this study follows

"Pre-registered" means that the rules were written down and locked before any results existed. This
matters because it is easy to pick a rule that makes the results look better once you have already
seen them. Some rules did have to change along the way, and every change was written down with its
date and its reason.

| File | What it is |
|---|---|
| [3_FINAL_RULES.md](docs/rules/3_FINAL_RULES.md) | The final rules that the study uses. **This is the main one to read** |
| [1_PRE_REGISTERED_RULES.md](docs/rules/1_PRE_REGISTERED_RULES.md) | The rules exactly as they were locked on 7 August 2026 |
| [2_AMENDMENT_LOG.md](docs/rules/2_AMENDMENT_LOG.md) | Every change made after that date, and why |

The final rules file is still being written, so it is empty for now. Until it is filled in, the rules
in force are the ones in file 1 with the changes in file 2 applied to them. The other two files will
stay here after that as well, so that anyone can check what changed.

**The most important change** happened on 9 August 2026, after some data had already been collected.
The program that sends the payments sometimes runs a little late, and a test is thrown out if it runs
too late to be trusted. The original rule threw out a test if the delay went above 250 milliseconds
(a quarter of a second). The final rule throws it out if the delay keeps growing during the test. If
the original rule had been kept, 67 of the 293 published tests would have been thrown out. The two
main results (200 per second for Polygon Edge and 150 for NEAR) pass both versions. The corrected
Polygon Edge limit of 340 per second does not: none of its five tests would pass the original rule.

---

## Reproduce the results

These steps recalculate every measured table in the paper from the individual payment records. You do
not need a cloud account, and it does not cost anything. You do need:

- Python 3.11 or newer
- [Git LFS](https://git-lfs.com), which is an add-on for Git that downloads large files
- about 2 GB of free memory and about 9 GB of free disk space

> **Please download the data only once.** Everybody who downloads this data shares one allowance of
> 10 GB per month, and a full copy is 3.7 GB. This is why step 1 skips the large files at first.

**Step 1. Get the code and install what it needs.** The first command downloads the code without the
large files. The third one creates a separate Python environment inside the folder, so nothing else
on your computer is affected.

```bash
GIT_LFS_SKIP_SMUDGE=1 git clone https://github.com/OnGodCR/Remittance-Research-Benchmarking.git
```
```bash
cd Remittance-Research-Benchmarking
```
```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-analysis.txt
```

**Step 2. Run the quick tests.** These check that the calculations and the exclusion rules do what
they are supposed to do. They use small made-up examples, so they take about a second and need no data.

```bash
.venv/bin/python -m unittest discover -s tests -t .
```

**Step 3. Download the data.** The clean file (0.7 GB) is enough for most of the tables:

```bash
git lfs install --local && git lfs pull --include "data/clean/*"
```
```bash
.venv/bin/python -m analysis.paper_tables --only 4.7 4.8 4.9 4.12 4.13 4.15 costs
```

The remaining tables also need the raw data, which is another 3 GB:

```bash
git lfs pull
```

**Step 4. Recalculate the results.** Each of these takes well under a minute on a laptop.

```bash
.venv/bin/python -m analysis.paper_tables
```
```bash
.venv/bin/python -m analysis.verify_clean
```
```bash
.venv/bin/python -m analysis.results
```

- `paper_tables` recalculates each table and compares it with the published numbers. If everything
  matches, the last line ends with "0 disagree".
- `verify_clean` starts from the raw data, applies the exclusion rules again, and checks that the
  outcome is the same as the published clean file. This shows that no test was quietly dropped.
- `results` prints every combination of network, payment size and load, including the ones that did
  not make it into the paper.

The raw data is stored in five parts, because GitHub does not accept a single file that large. None
of the steps above need them joined together, but `.venv/bin/python -m analysis.rebuild_raw` will do
it if you want one file (this uses another 3 GB of disk space).

The same steps can also be run on a brand new machine from the Actions tab of this repository, under
"Reproduce the results".

**What this cannot do** is repeat the experiments themselves. The networks were deleted once data
collection ended. The scripts and settings needed to build them again are in `terraform/` and
`scripts/`, but running them costs money.

---

## Where the study stands

**Data collection closed on 24 August 2026.** Both networks were deleted after all the data had been
copied into this repository. In total the study spent about $124 of a $300 budget. This is an
estimate based on how many hours the machines ran, since Google does not give an exact number without
extra setup. Nothing is running or costing money anymore.

Four questions were still open when collection ended. They are listed here so that nobody has to go
looking for them:

| Question | Where it stands |
|---|---|
| NEAR fell apart at 200 payments per second. Was that NEAR itself, or the program watching the payments? | **Still open.** The result (47.5 per second achieved, 76.3% failed) should always be quoted with this in mind. NEAR's main result of 150 per second is not affected |
| NEAR was run with a new block every 2 seconds. Would faster blocks change the verdict on its waiting time? | **Only a first look.** The typical wait dropped from 12.20 seconds to 7.18 seconds with 1.2-second blocks, but only three and two tests survived, and the rules ask for five |
| NEAR's test token had to be rebuilt for the later tests. Does the original behave the same way? | Not tested. The original is saved in `data/reference/contracts/` |
| What is Polygon Edge's real limit on full-size machines? | Not tested. The corrected limit of 340 per second was measured on machines with half the processors. It also comes with two warnings: payments were slow at that load (the slowest 5% took over 53 seconds), and its five tests only count under the changed lateness rule |

---

## Running a new experiment

This section is only for someone who wants to build a network and send new payments. You do not need
any of it to check the results above. **It costs money**, so please read the cost section first.

What follows is the first phase, a small network used to check that everything records correctly. Its
results are never used in the paper, and the analysis scripts leave them out automatically.

### Before you start

```bash
brew install opentofu jq
python3.12 -m venv .venv && .venv/bin/pip install web3 py-solc-x pandas pyarrow
gcloud auth login && gcloud auth application-default login
```

OpenTofu is the tool that creates and deletes the cloud machines from a written description. The last
line signs you in to your own Google Cloud account. A few of the later scripts also ask for your
project's ID, which you give them with `export GCP_PROJECT=your-project-id`.

### 1. Create the machines

```bash
cd terraform/phase1
cp terraform.tfvars.example terraform.tfvars   # fill in project ID and your IP
tofu init && tofu apply
```

This costs roughly **$0.60 to $0.80 per hour** while it is running, and nothing once it is deleted.

### 2. Start the blockchain

```bash
./scripts/bootstrap_cluster.sh
```

This collects the identity of each validator (a validator is one of the computers that runs the
blockchain and agrees on each new block), writes the startup file they all share, starts them, and
then checks that new blocks are actually appearing. The last check matters, because a network that
starts but never reaches agreement looks completely fine from the outside.

### 3. Create the test dollar and the wallets

```bash
.venv/bin/python -m scripts.deploy_and_fund \
  --rpc-url <from bootstrap output> --chain-id 100100 \
  --funder-key $(sed -n 1p keys/funder.txt) --senders 46
```

### 4. Send a small number of payments

```bash
.venv/bin/python -m harness.cli run \
  --config config/phase1.json --tps 5 --window 300 --amount 200
```

This is slow on purpose (5 payments per second for 300 seconds). The goal is to check that the
records match what really happened.

### 5. Export the data

```bash
.venv/bin/python -m analysis.export
```

### 6. Delete the machines

```bash
cd terraform/phase1 && tofu destroy
```

**Do not skip this step.** The automatic timers turn the machines off, but they do not delete the
disks, and the disks keep costing money.

---

## Keeping the cost under control

Google's budget alerts only send an email. **They do not stop the spending**, and a paid account has
no hard limit. Three things actually protected the budget in this study:

1. **A shutdown timer on every machine.** It is set when the machine starts and runs inside the
   machine itself, so it still works if every other script crashes.
2. **A check for idle machines.** If no test has been running for 30 minutes, the machine turns off.
3. **`tofu destroy`.** This is the only step that also deletes the disks.

The most likely way to waste money here is to forget about the machines after a long night of fixing
bugs. A network of 7 machines costs about $1.15 per hour, so leaving it on for a weekend would cost
around $80.

---

## Checking the measuring program first

```bash
.venv/bin/python -m harness.cli capacity
```

This sends the full range of payments to a stand-in that does nothing except wait. If there is a
limit in this test, it has to be a limit of the measuring program, since there is no blockchain
involved.

This check is more important than it sounds. If a test levels off at 200 payments per second, the
blockchain might have reached its limit, or the program might just not be able to send any faster.
Both would look identical in the results. The first would be a finding, and the second would be a
mistake in the study. On 7 August 2026 the program kept up 300 payments per second on a laptop while
running only 1.1 milliseconds late.

The check does have a gap. The stand-in never answers questions over a network, so it only proves that
the program can *send* fast enough. It does not prove that the program can *watch* fast enough, and
that turned out to matter for [NEAR](docs/results/near_methodology/generator_is_not_the_ceiling.md).

---

## Data

| File | What it holds |
|---|---|
| `data/raw/parts/` | Every payment from every test, split into five files. Nothing has been removed |
| `data/clean/all_runs_clean.parquet` | The 293 tests that the results are built from |
| `data/clean/exclusions.log` | Every test that was left out, along with the rule that caused it |
| `data/reference/node_events.csv` | When each validator went offline and when it came back |
| `data/reference/` | The prices and other outside numbers the study used, with their dates |
| `data/web/results.json` | A small summary for the RemitBridge website. The script that builds it stops if the published numbers do not come out the same |

The data keeps one row for each payment instead of only averages. This means that a question somebody
thinks of later can be answered from the records, without paying to run the networks again.

**Nothing is ever deleted.** A test that was left out of the results is still in the raw data with a
flag on it, so the two can be compared.

---

## How the repository is organized

```
harness/          the measuring program, which sends payments and records what happens to them
  core/           timing, sending many payments at once, and saving the records
  adapters/       the part that knows how to talk to each network
analysis/         cleans the data and recalculates the results
tests/            quick tests of the exclusion rules and the calculations
contracts/        the test dollar used on Polygon Edge
data/             every payment record, plus the outside prices and sources
docs/             results, rules, methods and archive (see Documents, above)
scripts/          starting the networks, funding wallets, running the tests
terraform/        descriptions of the cloud machines, including the shutdown timers
```

The timing, the sending and the saving are done by the same code for every network, and only the
adapter is different. This was done on purpose. If each network had been measured with a different
tool, a difference in the results could have come from the tools. Hyperledger Caliper, a well-known
tool for this kind of test, was not used for that same reason: it only supports one of the three
architectures.

---

## Cloud traps

These are mistakes that were made while running the machines, and each one cost time or money. They
are written down so that nobody has to make them twice. This list is more technical than the rest of
the page. The numbers stay the same because comments in `scripts/` and `terraform/` refer to them.

0. **A restarted series of tests begins again from the lowest load.** It does not continue from where
   it stopped. After Google took machines back twice, this quietly created 22 duplicate tests.
   `analysis/export.py` now removes duplicates, but the number of repeats should still be checked
   after any restart.
1. **When Google takes back a "spot" machine, the sending program and its database are wiped.** Spot
   machines are cheaper because Google can take them back at any time. The blockchain itself
   survives. They were still worth using, since rebuilding takes about 15 minutes and normal machines
   cost 4.5 times as much.
2. **Startup scripts run every time a machine starts**, and this includes restarts. That once reset
   who owned a folder and broke the validator setup. Every setup script now checks whether its work
   has already been done.
3. **The shutdown timer starts over after a restart**, so restarting a machine quietly gives it more
   time.
4. **Remote login only works from one home internet address**, which is set in the `terraform.tfvars`
   files. Home addresses change every few weeks. If the login hangs, compare the result of
   `curl -s https://ifconfig.me` with the file.
5. **Never put quotes inside quotes in `gcloud compute ssh --command`.** The command passes through
   three layers that each change the quotes without any warning. Copy a script over and run that instead.
6. **Starting a background job over a remote login keeps the login open forever.** Use
   `setsid nohup ... < /dev/null &` inside a script on the remote machine.
7. **`pgrep` on a Mac has no `-c` option**, and the error it prints looks like "zero programs
   running". Use `pgrep -f X | wc -l`.
8. **`pkill -f <pattern>` can match your own remote login command** and cut the connection.
9. **Copying a database while it is in use needs `VACUUM INTO`.** A plain copy comes out broken.
10. **The data files are larger than GitHub's 100 MB limit**, so they are kept in Git LFS. That
    includes 10 GB of storage and 10 GB of downloads per month on the free plan.
11. **Long commands are cut off after 10 minutes.** Run them in the background and check on them later.
12. **Google approved requests for about 50% more processors at a time, but refused to double them.**
    The limit ended up at 96 processors.
13. *(No longer applies. It was about a file that has since been deleted.)*
14. **Hours written with a leading zero crash some shell scripts**, because `08` is read as a number
    in a different counting system. Use `10#` in front of them.
15. **Never attach a copy of a startup disk to a machine while it is starting.** Two disks with the
    same name confused the machine, and 25 minutes were lost on 24 August.
16. **The `/opt/benchmark` folder on the machines belongs to the administrator**, so the sending
    program has to be run with `sudo`.

---

## Licence and citation

The code is under the [MIT licence](LICENSE), and the data and written documents are under
[CC BY 4.0](LICENSE-DATA.md). In plain terms, you can use any of it for anything, but please give
credit. The details for citing this work are in [CITATION.cff](CITATION.cff), and GitHub's "Cite this
repository" button will format them for you.
