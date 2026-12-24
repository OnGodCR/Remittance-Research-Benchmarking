# NEAR's outage tests: what they measure and what they cannot

In these tests, NEAR had to handle payments while its validators (the computers that run the blockchain)
were being turned off one at a time. The results are in [NEAR_ANALYSIS.md](../NEAR_ANALYSIS.md),
section 5. This document explains how the tests were designed, and why they cannot be compared directly with the same tests on Polygon Edge. In
the code and data they are called the "adversarial arm".

---

## 1. How the tests worked

There were 15 tests: three loads (100, 150 and 200 payments per second), $200 payments, and 5 repeats of each. The whole time, one
validator at a time was turned off for 15 to 45 seconds, with 20 to 60 seconds before the next one. Both networks were given the same
schedule, so that the difference between them would come from the networks and not from the outages.

Each result is then compared with the same load when everything was working. Without that comparison, nobody could tell whether payments
were failing because of the outages or because of the load.

### Why the loads are different from Polygon Edge

Polygon Edge was tested with outages at 100, 200 and 300 per second. For that network, these are below its limit, at its limit and above
it. NEAR has a lower limit (150), so it was given 100, 150 and 200 to match the same idea:

| | Below the limit | At the limit | Above the limit |
|---|---|---|---|
| Polygon Edge | 100 | 200 | 300 |
| NEAR | 100 | **150** | 200 |

The tests at 150 are the most important ones for NEAR. At 200, NEAR was already failing 76% of its payments with every validator working, so there was not much left
to learn there. They were run anyway, to show this and not just claim it.

---

## 2. Three ways the outages hit the two networks differently

| | Polygon Edge | NEAR | Harder on |
|---|---|---|---|
| **Share of the network that goes offline** | 1 of 4 (25%) | 1 of 8 (12.5%) | Polygon Edge |
| **What is left where it happens** | 3 of 4 validators | The shard goes from 2 validators to 1 | NEAR |
| **What it costs to come back** | The validator takes part again after restarting | It can be removed for about 4 hours | NEAR |

These do not all point in the same direction, so all three should be mentioned. Only naming one of them would make one
network look better or worse than the evidence allows.

The first two come from how small the test networks were. Google Cloud only allowed 96 processors, which was enough for 8 NEAR validators
over 4 shards, or exactly 2 for each shard. The third one is different, because it is part of how NEAR is designed.

---

## 3. NEAR removes validators that were offline

NEAR keeps score of how much work each validator does. Time is divided into periods called epochs, which took about 2 hours in this network. If a
validator does less than 90% of its work in an epoch, it is removed from the network. To come back, it has to apply again, and
that only takes effect two epochs later. So an outage of a few minutes can cost a validator about **4 hours**.

This happened twice by accident while the network was being set up, when Google took back two of the machines:

| | First validator | Second validator |
|---|---|---|
| When it stopped | 11 August, 11:31 UTC | 12 August, 00:04 UTC |
| How long it was gone | Minutes | Minutes |
| Its score afterwards | 19% (91 of 467 blocks) | 63% |
| What happened | Removed | Removed |
| Back in the network | 12 August, about 03:07 UTC | 12 August, about 05:07 UTC |

The second one is the more interesting case. It was working perfectly again within minutes, but it was removed anyway, because it could
not make up for what it had already missed.

This matters for remittances. It means that a short problem can take away part of the network for hours, even when it is fixed right away. Polygon Edge does not have a rule like this. How quickly
its validators recover was not measured, though.

---

## 4. Why the tests could still be run

A validator is only removed two epochs after it did badly, so there is a period of at least two hours where the network still counts
all 8. The 15 tests took about 80 minutes, which fits inside that. The script checks how much time is left and refuses to start if it is
not enough.

Because of this, every test ran on a network that officially had 8 validators, with one of them unreachable at times. The tests do **not** show how NEAR
works after a validator has been removed for hours.

---

## 5. How harsh the tests were compared with real life

| | This study | The real NEAR (12 August 2026) | How much harsher |
|---|---|---|---|
| Share of all validators taken offline | 1 of 8 (12.5%) | 1 of 422 (0.24%) | About 53 times |
| Share of one shard taken offline | 1 of 2 (50%) | 1 of 10 (10%) | About 5 times |
| Time with a validator offline | 50.3% | 0.1% is the goal | About 500 times |

(The plan was for a validator to be offline about 43% of the time. It ended up being 50.3%, because turning a machine off and on takes a few extra seconds.)

The tests show how sensitive NEAR is to losing a validator. They are not a prediction of what the real NEAR would do.

---

## 6. Two rules the script followed

- **The first validator was never turned off.** Every payment was sent through it, so turning it off would only have shown that
  the measuring program had lost its connection.
- **Never more than one at a time.** With 2 validators per shard, two outages could have left a shard with none. That would have broken the
  network completely, and nothing would have been learned from it.

---

## 7. Where the data is

Every outage is listed in `data/reference/node_events.csv`, with the test it happened in, the validator, and the number of seconds since that
test started. This makes it possible to line up the outages with the payments. The tests are in `data/clean/all_runs_clean.parquet`, with `arm` set to `adversarial`.

---

## 8. What can and cannot be said

**These tests support:**

- the difference between NEAR with and without outages at 100, 150 and 200 per second
- that a NEAR validator can be removed for hours after a short outage, which was seen twice
- that a shard with 2 validators is down to one during an outage

**They do not support:**

- any prediction about the real NEAR
- anything about NEAR with a validator missing for a long time
- one single number that says how much more fragile NEAR is than Polygon Edge, because of the differences in section 2
