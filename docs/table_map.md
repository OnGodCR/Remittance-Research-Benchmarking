# Which script and data file is behind each table

Table numbers follow `docs/archive/section4_final.md`. If the paper numbers a table differently, match on
its title.

`analysis/paper_tables.py` recomputes every measured table from the payment records and compares
it with the published figures. To check one table:

```bash
.venv/bin/python -m analysis.paper_tables --only 4.7
```

In the last column, **clean** is `data/clean/all_runs_clean.parquet` and the raw parts are in
`data/raw/parts/`. A *phase* is the label each group of tests carries in the data.

## Measured tables

| Table | What it shows | Check with `--only` | Data |
|---|---|---|---|
| 4.3 | Lightning routing fees | `4.3` | `raw-lightning`, all four Lightning phases. Fee policy: `LIGHTNING_EVIDENCE.md` |
| 4.6 | Polygon as realism was added | `4.6` | `raw-polygon-02`: phases `phase-2-step1-pilot`, `step0-baseline-hw`, `step1-impairment`, `step3-background`, `step4-adversarial` |
| 4.7 | Polygon by load | `4.7` | clean |
| 4.8 | Polygon failures by payment size | `4.8` | clean |
| 4.9 | Polygon with a validator offline | `4.9` | clean, `data/reference/node_events.csv` |
| 4.11 | NEAR by load | `4.11` | clean; the 300/sec row is in `raw-near` because a rule excludes it |
| 4.12 | NEAR failures by payment size | `4.12` | clean |
| 4.13 | NEAR with a validator offline | `4.13` | clean, `data/reference/node_events.csv` |
| 4.14 | Summary of all three | `4.7 4.9 4.11 4.13 costs` | as above |
| 4.15 | Private networks against mainnet | `4.15` | clean; mainnet readings in `data/reference/mainnet_pricing.json`, method in `analysis/calibration.py` |

## Measured figures that are in the text, not in a table

| Figure | Section | Check with `--only` | Data |
|---|---|---|---|
| Polygon's 340/sec limit; 300.4/sec achieved; drop to 37% of peak at 600/sec | 4.2.3 | `polygon-limit` | `raw-polygon-01` phase `phase-6-knee`; `raw-polygon-02` phase `phase-6-endpoints-four` |
| Cost per payment | 4.2.6, 4.3.6 | `costs` | clean; prices in `data/reference/mainnet_pricing.json` and `data/reference/calibration_2026-08-09.md` |
| NEAR re-test on 23 August, and faster blocks | 4.3.2 | `near-retest` | `data/near_supplementary/c_raw.parquet` |
| What the exclusion-rule change of 9 August affects | not yet in the paper | `rule-change` | clean |

## Tables with nothing to recompute

| Table | What it shows | Source |
|---|---|---|
| 4.1 | Lightning testbed against the live network | Our counts: `METHODOLOGY_LOG.md`. Live network: Waugh and Holz (2020) |
| 4.2 | Lightning success by payment size | Waugh and Holz (2020), quoted in `LIGHTNING_EVIDENCE.md` |
| 4.4 | Lightning evidence against the planned measures | `LIGHTNING_EVIDENCE.md`; its cost row is Table 4.3 |
| 4.5 | Polygon setup | `METHODOLOGY_LOG.md`, `terraform/`, `scripts/inject_impairment.sh` |
| 4.10 | NEAR setup | `METHODOLOGY_LOG.md`, `terraform/`, `scripts/inject_impairment_near.sh` |

## Two wider checks

- `analysis/verify_clean.py` applies the exclusion rules to the raw data again and confirms that
  the result is the published clean file.
- `analysis/results.py` prints every combination of network, amount and load, with 95% intervals.
