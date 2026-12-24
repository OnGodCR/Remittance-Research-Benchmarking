# The raw data

This folder holds every payment from every test in the study, 24,565,581 in total. Nothing has been removed. Tests that
were left out of the results are here too, with a flag that marks them.

## Why it is split into parts

All of this used to be one file called `all_runs_raw.parquet`. GitHub does not accept any single file above 2 GB, and
this one grew past that. It is now stored as five smaller files in the `parts/` folder. The split is by network first, so that somebody who only
wants to check NEAR does not have to download Polygon Edge as well. Polygon Edge was still too large, so it has two parts.

The scripts that recalculate the paper's tables read the parts directly, so you do not have to do anything. If you want the single file
back, this command puts it together (it needs about 3 GB of disk space):

```bash
.venv/bin/python -m analysis.rebuild_raw
```

This one does the opposite. It is only needed after new tests have been added:

```bash
.venv/bin/python -m analysis.split_raw
```

## How to check that nothing is missing

Every row is in exactly one part, and the script that splits the file stops if the numbers do not add up. The file
`parts/manifest.csv` lists which tests are in which part and how many rows they have, so anybody can add them up.

Making the file smaller by keeping only some of the payments was never an option. The whole reason for publishing the raw data next to the
clean data is that a reader can compare the two and see that no inconvenient result was dropped.

What each column means is explained in [data_dictionary.md](../../docs/data_dictionary.md).
