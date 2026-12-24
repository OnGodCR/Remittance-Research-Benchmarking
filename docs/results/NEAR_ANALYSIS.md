# NEAR (sharding): full results

Sharding means splitting one blockchain into smaller groups, called shards, that can work at the same
time. In theory, more shards means more payments. NEAR is a real network that works this way, so it was used to
represent sharding in this study. This document explains how it was tested, what happened, and which
questions are still open.

All numbers come from `data/clean/all_runs_clean.parquet`, unless the text says otherwise. Data
collection for the main results ended on 13 August 2026, and a second round of tests was run on 22 and 23 August.

**How the network was set up:** 8 validators (the computers that run the blockchain and agree on each
new block) were split over 4 shards, so each shard had 2. They were in the same four regions as the
Polygon Edge network: Virginia, Mumbai, Singapore and London. Each machine had 8 processors and 32 GB of memory. The
software was nearcore 2.13.3, the same protocol version that the real NEAR was running at the time. The extra delay, the
lost data and the background traffic were also the same as for Polygon Edge. Every test payment moved
a stablecoin (a digital dollar), and it only counted as settled once NEAR called it final.

---

## 1. The main result: 150 payments per second

| Offered (per second) | Achieved | 95% range | Failed | Median | p95 | p99 |
|---|---|---|---|---|---|---|
| 10 | 9.8 | 9.6 to 9.9 | 1.37% | 11.33 s | 12.76 s | 15.38 s |
| 25 | 24.8 | 24.6 to 24.9 | 0.88% | 11.20 s | 12.33 s | 14.27 s |
| 50 | 49.8 | 49.5 to 50.1 | 0.41% | 11.29 s | 12.43 s | 14.08 s |
| 100 | 100.0 | 99.3 to 100.7 | 0.16% | 11.68 s | 13.18 s | 15.37 s |
| **150** | **150.1** | **149.6 to 150.6** | **0.15%** | 12.43 s | 19.20 s | 23.25 s |
| 200 (4 tests) | 47.5 | 26.3 to 68.7 | 76.30% | 35.48 s | 57.85 s | 59.56 s |
| 300* | 9.9 | 8.0 to 11.6 | 96.69% | 44.85 s | 58.45 s | 59.50 s |

All of these are $200 payments, with 5 tests per row unless it says otherwise. The median is the
typical waiting time, p95 is the time that 95% of successful payments beat, and p99 is the same for 99%.
The 95% range shows how much the average could move if the tests were run again.

**NEAR's sustainable throughput is 150 payments per second.** The rule was fixed before testing: at least 90% of
the offered payments have to be achieved, and fewer than 5% can fail.

*The tests at 300 per second were thrown out by a rule, so they are not part of the results. During all 20 of them,
the measuring program fell 57 to 83 milliseconds further behind its schedule, and the rule allows 50. They are still shown here
because leaving the row empty would hide that all 20 tests failed in the same way, with 94.2% to 99.7% of payments
failing.

---

## 1b. Three things to know before using these numbers

**(a) The blocks were slower than normal.** NEAR usually makes a new block every 0.6 seconds. With
validators on different continents, the network could not reach agreement that fast and got stuck. Its blocks were
set to 2 seconds, which was the fastest setting that worked. A NEAR payment needs a certain
number of blocks before it is final, so slower blocks make every payment slower. Every waiting time in this document
depends on that setting. Polygon Edge ran at its own normal speed (also about 2 seconds), so this is
a real difference between the two setups.

A second round of tests on 23 August gives an idea of how much it matters. The typical payment took 12.20 seconds with
2-second blocks and 7.18 seconds with 1.2-second blocks. The p95 went from 15.07 to 8.20 seconds, which would be fast
enough to pass the study's 10-second limit. But only 3 tests and 2 tests were usable, and the rules ask for 5, so
this can only be treated as a first look.

**(b) Every payment was processed on one shard.** A stablecoin on NEAR is run by a program called a
contract, and that contract lives on one shard. About three quarters of the payments did cross from one
shard to another, because the sender's account was somewhere else. But all of them had to go to the contract's shard
to be processed. So sharding spread out the work of accepting payments, and never the work of carrying
them out. The 150 per second is really the limit of one shard.

This is not a flaw in the test. Real stablecoins are also run by a single contract, so a real remittance system on NEAR
would have the same problem.

**(c) The result at 200 per second is close to being thrown out.** The rule removes a test if the delay of the measuring
program grows by more than 50 milliseconds. At 200 per second, the tests that were kept had growth between 22.8 and 46.8, and the
two that were removed had 51.9 and 54.3. There is no clear gap between them. The conclusion does not depend on where the line is, though. With the
excluded test left out, NEAR achieved 47.5 per second with 76.3% failing. With it added back in, it achieved 44.9 with 77.6%
failing. Both are far from sustainable.

---

## 2. What happens above the limit

NEAR does not slow down a little when it gets too many payments. The failure rate went from 0.15% to 76.30%
to 96.69% over three steps.

This matters for remittances because the busiest days are easy to predict: paydays and holidays. A network
that delivers payments late on those days is annoying. One that delivers almost none of them is a much larger problem.

**An open question.** It is not certain that all of this comes from NEAR. The measuring program has to ask
about every waiting NEAR payment separately, five times per second. When payments pile up, that is an enormous number of questions, and
the program itself starts to fall behind. The study could not separate the two effects. The result at 200 per second
should always be mentioned together with this. The result at 150 is not affected, because the program
stayed well within the rule there. The details are in
[generator_is_not_the_ceiling.md](near_methodology/generator_is_not_the_ceiling.md).

**A correction.** This section used to say that NEAR collapses while Polygon Edge slows down gently. That was withdrawn on
19 August, because Polygon Edge also collapses once it is pushed far enough. The comparison is in
[COMPARISON.md](COMPARISON.md), section 2.

### What the failed payments were

At 200 per second, the 76.3% that failed can be split up like this:

| What happened to the payment | Share of all payments | Share of the failed ones |
|---|---|---|
| It was in a final block, but had not been fully carried out within 60 seconds | 25.8% | About a third |
| It did become final, but only after the 60 seconds were over | 20.1% | About a quarter |
| It was carried out, but was not final yet | 18.7% | About a quarter |
| NEAR said that the payment did not exist, so it was never accepted | 11.5% | About 15% |

So most of them were late, not lost. They still count as failed. The study decided before testing that a payment
that takes more than 60 seconds has failed, because the person at the other end is standing there
without their money.

### The fastest possible payment

The fastest NEAR payment in the whole study took 7.90 seconds, and the fastest $200 payment took 8.49. For Polygon
Edge, those were 1.22 and 1.41 seconds. A NEAR payment has to be accepted on one shard, usually passed on to another, and then
become final, and each of those steps takes at least one block. With 2-second blocks this adds up quickly.

---

## 3. The size of the payment does not matter

| Amount | Achieved at 150 per second | Failed |
|---|---|---|
| $10 | 150.0 | 0.17% |
| $50 | 150.0 | 0.19% |
| $200 | 150.1 | 0.15% |
| $500 | 145.2 | 2.99% |

NEAR charges for computing work and not for the amount of money, so this is what was expected. The $500 row looks
worse, but that comes from one test out of five, which achieved 127.3 per second with 14.39% failing. The
other four were normal (0.05% to 0.35% failing). Something most likely disturbed that one test.

---

## 4. What a payment costs

Each payment used 2.2153 × 10¹² units of computing work on average (NEAR also calls this "gas", but its units are much
smaller than Polygon's). This was measured on the private network, where it is the same as on the real one. On 12 August 2026,
the real network was charging its lowest possible price for that work, and one NEAR coin cost $1.65. That gives:

**$0.000366 per payment**

| Network | Cost of a $200 payment | How it compares with NEAR |
|---|---|---|
| **NEAR** | **$0.000366** | |
| Polygon Edge | $0.0006 | About 1.6 times more |
| Lightning | $0.0523 | About 143 times more |

NEAR is the cheapest of the three. But all of them are under the $0.10 limit that the study set, and the difference between NEAR
and Polygon Edge is a tiny fraction of a cent. So the cost is not what decides between those two.

---

## 5. What happens when validators go offline

In 15 more tests, one validator at a time was turned off for 15 to 45 seconds, with 20 to 60 seconds between
outages. These are the same outages that Polygon Edge was given.

| Offered (per second) | Everything working | With outages | 95% range | Throughput lost |
|---|---|---|---|---|
| 100 | 100.0, 0.16% failed | 68.4, 31.72% failed | 39.1 to 95.3 | **31.6%** |
| 150 | 150.1, 0.15% failed | 35.4, 76.36% failed | 3.8 to 69.3 | **76.4%** |
| 200 | 47.5, 76.30% failed | 0.1, 99.95% failed | 0.0 to 0.3 | almost everything |

At its limit, NEAR lost about three quarters of its throughput. Polygon Edge lost about a quarter at its own limit. The ranges
are very wide, because the outages came at random moments, so they should be quoted along with the averages.

**Why NEAR was hit harder.** Each shard only had 2 validators, so one outage left a shard with a single one.
NEAR needs every shard to do its part before anything becomes final. Polygon Edge still had 3 of its 4
validators in the same situation. The small shards are a result of the 96 processors that Google Cloud allowed, and they
are not a rule of sharding. The real NEAR has about 10 validators in each shard. On top of that, a NEAR validator that misses too much work is removed from the network
for about 4 hours. All of this is explained in
[adversarial_arm.md](near_methodology/adversarial_arm.md).

**Compared with the real NEAR**, these tests were extremely harsh:

| | This study | The real NEAR | How much harsher |
|---|---|---|---|
| Share of validators taken offline | 1 of 8 (12.5%) | 1 of 422 (0.24%) | About 53 times |
| Share of one shard taken offline | 1 of 2 (50%) | 1 of 10 (10%) | About 5 times |
| Time with a validator offline | 50.3% | About 0.1% is the goal | About 500 times |

This shows how sensitive NEAR is to losing a validator in a small network. It does not predict how the real one would do.

---

## 6. Do shorter outages help? (an extra test)

After seeing those results, 5 more tests were run at 150 per second with outages that happened less often. This was
decided after seeing data, so it is an exploratory test, and it is kept apart from the planned ones.

| | Time with a validator offline | Achieved | 95% range | Failed |
|---|---|---|---|---|
| No outages | 0% | 150.1 | 149.6 to 150.6 | 0.15% |
| Planned outage tests | 50.3% | 35.4 | 3.8 to 69.3 | 76.36% |
| Fewer outages | 15.4% | 47.9 | 0.6 to 107.0 | 67.99% |

There were about a third as many offline minutes, but the result was not clearly better. The two ranges overlap almost
completely. That does not prove that shorter outages make no difference. It only means that five tests with such different results
(from 0 to 149.3 per second) cannot show it either way.

One possible reason is that the network did not have enough time to recover. Validators were still about 120 blocks behind
several minutes after the outages stopped. This was not tested any further.

(An earlier version of this section said that validators were offline 4% of the time here and 43% in the planned tests. Those were
the planned values. The records show 15.4% and 50.3%.)

---

## 7. Compared with the real NEAR

The real NEAR carried about 4.8 payments per second on 12 August 2026, so this study's 150.1 is about 31 times more. That mostly shows how quiet the
real network was, and it says nothing about its limit. Its blocks were only 0.04% full, so trying to work out the
limit from that would mean multiplying a tiny sample by about 2,500. The study leaves that number out on purpose.

---

## 8. The estimate for 10 shards (withdrawn)

An earlier version estimated that NEAR would reach 372 payments per second with the 10 shards of the real network. **It was
withdrawn on 14 August 2026 and should not be used.** It assumed that four shards were sharing the work, when
only one of them was (see 1b).

What replaced it is more useful for this paper: **if a stablecoin is run by a single contract, adding shards to NEAR
does not let it handle more payments.** Splitting the stablecoin over several contracts might help, but that would also split up
the money, and it was not tested.

---

## 9. What these results do and do not show

**They show that:**

- NEAR can handle 150 payments per second at $200 in this setup, with 2-second blocks
- it is the cheapest of the three networks per payment
- it is very sensitive to losing a validator when each shard only has two

**They do not show:**

- how many payments the real NEAR could handle
- how the real NEAR would react to losing validators
- whether the collapse at 200 per second comes only from NEAR
- whether sharding works in general, since this was one network with 4 of its usual 10 shards

**Two claims were withdrawn** and should not be repeated from older versions. The first is that tests had proven the limit was
NEAR's own and not the measuring program's (withdrawn on 23 August). The second is that NEAR collapses "unlike Polygon" (withdrawn on 19 August).
