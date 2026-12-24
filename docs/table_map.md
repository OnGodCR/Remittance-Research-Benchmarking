# Which script and data file is behind each table

This page is for anyone who wants to check a specific number in the paper. For every table it says which command
recalculates it and which file the data comes from.

The table numbers are the ones used in the paper. If a later version of the paper numbers them differently, go by the title of the table.

The script `analysis/paper_tables.py` recalculates every measured table from the payment records and compares the outcome with
the published numbers. To check only one table, add its number:

```bash
.venv/bin/python -m analysis.paper_tables --only 4.7
```

Two words in the tables below need an explanation. **Clean** means the file `data/clean/all_runs_clean.parquet`, which holds
the tests that the results are built from. A **phase** is the label that each group of tests has in the data. Names that start with
`raw-` are files in `data/raw/parts/`.

## Tables that were measured in this study

| Table | What it shows | Use `--only` with | Data |
|---|---|---|---|
| 4.3 | Lightning routing fees | `4.3` | `raw-lightning`, all four Lightning phases. The fee rates are in [LIGHTNING_ANALYSIS.md](results/LIGHTNING_ANALYSIS.md) |
| 4.6 | Polygon Edge as more realistic conditions were added | `4.6` | `raw-polygon-02`, phases `phase-2-step1-pilot`, `step0-baseline-hw`, `step1-impairment`, `step3-background` and `step4-adversarial` |
| 4.7 | Polygon Edge at each load | `4.7` | Clean |
| 4.8 | Polygon Edge failures by payment size | `4.8` | Clean |
| 4.9 | Polygon Edge with one validator offline at a time | `4.9` | Clean, and `data/reference/node_events.csv` |
| 4.11 | NEAR at each load | `4.11` | Clean. The row for 300 per second is in `raw-near`, because a rule left it out of the clean file |
| 4.12 | NEAR failures by payment size | `4.12` | Clean |
| 4.13 | NEAR with one validator offline at a time | `4.13` | Clean, and `data/reference/node_events.csv` |
| 4.14 | Summary of all three networks | `4.7 4.9 4.11 4.13 costs` | The same as the tables above |
| 4.15 | The private networks compared with the real ones | `4.15` | Clean. The readings from the real networks are in `data/reference/mainnet_pricing.json`, and the method is in `analysis/calibration.py` |

## Measured numbers that are in the text and not in a table

| Number | Section | Use `--only` with | Data |
|---|---|---|---|
| Polygon Edge's limit of 340 per second, the 300.4 per second, and the drop to 37% at 600 per second | 4.2.3 | `polygon-limit` | `raw-polygon-01`, phase `phase-6-knee`, and `raw-polygon-02`, phase `phase-6-endpoints-four` |
| Cost per payment | 4.2.6 and 4.3.6 | `costs` | Clean. The prices are in `data/reference/mainnet_pricing.json` and `data/reference/calibration_2026-08-09.md` |
| NEAR's second round of tests, and faster blocks | 4.3.2 | `near-retest` | `data/near_supplementary/c_raw.parquet` |
| What changed because of the rule change on 9 August | 6.5 | `rule-change` | Clean, plus the two files used for `polygon-limit` |

## Tables that cannot be recalculated

These are either quotes from published research or descriptions of the setup, so there is nothing to calculate.

| Table | What it shows | Source |
|---|---|---|
| 4.1 | The private Lightning network compared with the real one | This study's counts are in `METHODOLOGY_LOG.md`. The real network is from Waugh and Holz (2020) |
| 4.2 | Lightning's success rate by payment size | Waugh and Holz (2020), also in `LIGHTNING_EVIDENCE.md` |
| 4.4 | What is known about Lightning for each planned measurement | `LIGHTNING_EVIDENCE.md`. The cost row comes from Table 4.3 |
| 4.5 | How Polygon Edge was set up | `METHODOLOGY_LOG.md`, `terraform/` and `scripts/inject_impairment.sh` |
| 4.10 | How NEAR was set up | `METHODOLOGY_LOG.md`, `terraform/` and `scripts/inject_impairment_near.sh` |

## Two checks that cover everything

- `analysis/verify_clean.py` starts from the raw data, applies the exclusion rules again, and checks that this gives the
  published clean file.
- `analysis/results.py` prints every combination of network, payment size and load, with 95% ranges.
