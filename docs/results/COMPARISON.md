# All three networks side by side

This document puts the results for Polygon Edge (a sidechain), NEAR (sharding) and Lightning
(off-chain) next to each other, and says how much each number can be trusted. It is the best place to
start if you want the findings without reading the whole paper. The numbers for Polygon Edge and NEAR
come from this study's own payment records, and anyone can recalculate them with
`analysis/paper_tables.py` (the README explains how).

A few words are used everywhere below, so here is what they mean:

- **Offered** is how many payments per second were sent to the network, and **achieved** is how many
  per second actually settled in time.
- **Settled** means that the payment is final and cannot be reversed. A payment that has not settled
  within 60 seconds counts as **failed**, even if it goes through later.
- **Median (p50)** is the typical waiting time: half of the payments were faster and half were
  slower. **p95** is the time that 95% of payments beat, so it shows what the slowest 5% went through.
  p99 is the same idea for the slowest 1%. These matter because an average can hide the family that waited
  the longest.
- **Sustainable** means that the network achieved at least 90% of the offered payments, with fewer
  than 5% failing. This rule was fixed on 7 August 2026, before any results existed.
- **Validators** are the computers that run a blockchain and agree on each new block.

---

## Read this before using any table

The three networks were not measured in the same way, and no table can hide that.

| | Polygon Edge | NEAR | Lightning |
|---|---|---|---|
| Throughput and failures | Measured in this study | Measured in this study | Taken from published research (Waugh and Holz, 2020) |
| Tests finished, out of 140 planned (7 loads, 4 payment sizes, 5 repeats) | 140 | 118 in the results; 22 were thrown out by a rule | None |
| Cost per payment | Measured, then priced at real rates | Measured, then priced at real rates | Estimated from measured route lengths |
| What was sent | A test stablecoin (a digital dollar) | A test stablecoin | Bitcoin |
| Tests with validators going offline | 15 | 15, plus 5 exploratory | None |

**Why Lightning is different.** This study did build a private Lightning network, but it only had 51
channels. The real network had between 31,400 and 31,800 when Waugh and Holz measured it, which is
about 620 times more. On Lightning, a payment only works if there is a route where every channel along
the way holds enough money. This means that the number of channels decides how well the network
works, so a network that small cannot act like the real one. Its reliability is therefore taken from
published measurements of the real network. The full explanation is in
[LIGHTNING_ANALYSIS.md](LIGHTNING_ANALYSIS.md).

Lightning also has no stablecoin built into it. A dollar has to be turned into bitcoin and back again,
which is a step the other two do not need.

---

## 1. How many payments per second each network can handle

Every test here used $200 payments. The percentage in brackets is the share that failed.

| Offered (per second) | Polygon Edge achieved | NEAR achieved |
|---|---|---|
| 10 | 9.9 (0.00%) | 9.8 (1.37%) |
| 25 | 25.0 (0.00%) | 24.8 (0.88%) |
| 50 | 50.0 (0.00%) | 49.8 (0.41%) |
| 100 | 100.1 (0.00%) | 100.0 (0.16%) |
| 150 | 150.3 (0.00%) | **150.1 (0.15%)**, NEAR's highest sustainable load |
| 200 | **200.9 (0.00%)**, Polygon Edge's highest sustainable load | 47.5 (76.30%) |
| 300 | 270.5 (9.97%) | 9.9 (96.69%)* |

*These NEAR tests at 300 per second were thrown out by an exclusion rule, because the measuring
program kept falling further behind during them. They are shown so that nobody wonders what happened,
but they are not part of the results. All 20 tests at that load told the same story, with 94% to 99.7%
of payments failing.

So the sustainable throughput at $200 is:

- **Polygon Edge: 200 payments per second**
- **NEAR: 150 payments per second**
- **Lightning: unknown.** No published figure was found. What is known is that the share of payments
  that succeed drops from 71.92% at $0.01 to 17.30% at $100.

For context, if every remittance in the world was a $200 transfer, there would be roughly 140 to 150
of them per second on average. Both networks can handle the average. Polygon Edge has some room left
over for busy days like paydays and holidays, and NEAR has almost none.

---

## 2. What happens when a network gets more than it can handle

| | Offered | Achieved | Failed |
|---|---|---|---|
| Polygon Edge, one step above its limit | 300 | 270.5 | 9.97% |
| NEAR, one step above its limit | 200 | 47.5 | 76.30% |

NEAR gets much worse very quickly. Its failure rate goes from 0.15% to 76.30% to 96.69% over three
steps. The throughput at 200 per second is less certain (the 95% range goes from 26.3 to 68.7), but the failure rate
makes the point clearly enough. There is one open question here. Part of this drop could come from the
measuring program and not from NEAR, because the program has to check on every waiting NEAR payment one
by one. This was never settled, and it is explained in
[generator_is_not_the_ceiling.md](near_methodology/generator_is_not_the_ceiling.md).

**A correction.** An earlier version of this document said that Polygon Edge slows down gently while
NEAR falls apart. That claim was withdrawn on 19 August 2026. The planned tests for Polygon Edge
stopped at 300 per second, which is right around its limit, so nobody had looked at what happens
after it. When the load was pushed higher, Polygon Edge collapsed too:

| Offered (per second) | 300 | 400 | 500 | 600 |
|---|---|---|---|---|
| Polygon Edge achieved, 5 tests each | 300.4 | 209.8 | 141.2 | 110.0 |

At 600 per second it only managed 37% of its best result. NEAR is still worse, since at twice its
limit it only manages about 7%. So both of them collapse, and NEAR does it faster.

### Why these numbers are higher than the ones in section 1

The table above shows 300.4 per second at a load of 300, but section 1 shows 270.5. The difference is
in how the payments were checked. In the main tests, one single computer received every payment and
also answered every question about whether a payment had settled. Later tests showed that this one
computer was falling behind while the others were mostly idle. When the questions were spread over
all four computers, the network handled 300.4 per second with no failures, even though the machines had half as
many processors.

By the study's rule for throughput, the limit in that setup is 340 per second. That number needs three
warnings whenever it is used:

1. It was measured on a separate network with smaller machines, so it does not replace the main result of 200.
2. Payments were slow at that load. The typical payment took 21.85 seconds, and the slowest 5% took
   more than 53 seconds. That is far above the 10-second limit used for the final decision.
3. None of its five tests would pass the original rule about the measuring program running late. They
   only count under the version of the rule that was adopted on 9 August.

The details are in [POLYGON_RPC_BOTTLENECK.md](POLYGON_RPC_BOTTLENECK.md).

---

## 3. How long a payment takes

This table combines all $200 payments at every load that each network could sustain.

| | Median | p95 | p99 | Fastest payment |
|---|---|---|---|---|
| Polygon Edge | 3.32 s | 4.46 s | 5.26 s | 1.41 s |
| NEAR | 11.81 s | 16.09 s | 21.59 s | 8.49 s |
| Lightning | 13.12 s (published, real network) | Nobody has published one | Nobody has published one | Not known |

**NEAR's times depend on a setting.** NEAR normally makes a new block every 0.6 seconds. With
computers spread over four regions of the world, the network could not reach agreement that quickly, so its blocks
were set to 2 seconds. A NEAR payment needs a certain number of blocks before it is final, so slower
blocks mean slower payments. Polygon Edge ran at its own normal speed, which is also about 2 seconds
per block.

Lightning's 13.12 seconds comes from a 2019 study that sent test messages through the real network. It
measures how long it takes to reach somebody, and it does not measure how long a real payment takes to
finish. The small private Lightning network had a median of 1.51 seconds, but it is far too small to compare.

---

## 4. What a $200 payment costs

| | Cost | Does it grow with the amount? | Where it comes from |
|---|---|---|---|
| NEAR | $0.000366 | No | Measured computing work, priced at real NEAR rates |
| Polygon Edge | $0.0006 | No | Measured computing work, priced at real Polygon rates |
| Lightning | $0.0523 | Yes | Measured route length, priced at published fee rates |

Fees on a private network are set by whoever runs it, so reporting them would only be reporting this
study's own settings. Because of this, the study measured how much computing work each payment needs
(blockchains call this "gas") and multiplied it by what that work cost on the real networks in August
2026.

Polygon and NEAR charge for the work and not for the amount, so sending $500 costs the same as sending
$10. Lightning charges a small percentage. At $500 its fee is $0.1467, which is above the $0.10 limit
that this study set for a recommended network. The $200 and $500 Lightning numbers are based on only 3 and 2 tests, and
they leave out the cost of opening a channel.

All three are tiny next to the $12 or so that a normal $200 remittance costs today. NEAR is the
cheapest, but the difference between it and Polygon Edge is about two hundredths of a cent, which no family
would ever notice. The order could also flip, since these prices change every day.

---

## 5. What happens when computers go offline

In these tests, one validator at a time was turned off for 15 to 45 seconds, with 20 to 60 seconds in
between.

| Offered (per second) | Polygon Edge, all working | Polygon Edge, with outages | Lost | NEAR, all working | NEAR, with outages | Lost |
|---|---|---|---|---|---|---|
| 100 | 100.1 | 99.4 | 0.8% | 100.0 | 68.4 | 31.6% |
| 150 | 150.3 | Not tested | | 150.1 | 35.4 | 76.4% |
| 200 | 200.9 | 148.4 | 26.1% | 47.5 | 0.1 | almost everything |
| 300 | 270.5 | 156.2 | 42.2% | 9.9 | Not tested | |

It would be a mistake to read this as "sharding breaks easily". The two networks were put through the
same outages, but the outages did not hurt them equally:

| | Polygon Edge | NEAR | Harder on |
|---|---|---|---|
| Share of the network that goes offline | 1 of 4 (25%) | 1 of 8 (12.5%) | Polygon Edge |
| What is left where it happens | 3 of 4 validators | 1 of the 2 validators in that shard | NEAR |
| What happens when it comes back | It takes part again | It can be removed for about 4 hours | NEAR |

The first two rows come from the size of the test networks, which was limited by how many processors
Google Cloud allowed (96). Only the last row is about how NEAR itself is designed.

These outages were also far harsher than real life. A validator was offline about half the time in
both sets of tests (49.2% for Polygon Edge and 50.3% for NEAR), while real validators are expected to be online 99.9% of the time. So
this shows how sensitive each network is to losing a computer. It does not predict how the real
networks would behave.

---

## 6. How the test networks compare with the real ones

| | Real network on 12 August 2026 | This study's sustainable rate | Compared with real activity | Compared with real capacity |
|---|---|---|---|---|
| Polygon | 79.6 per second | 200.9 | 2.52 times | 0.72 times |
| NEAR | 4.8 per second | 150.1 | 31.3 times | Cannot be worked out |

The first comparison only says how busy the real network was that day. The second is more useful,
because it compares against the most the real network could carry. The test network reached about 72%
of what the real Polygon could, so the Polygon results do not look exaggerated.

The same comparison is not given for NEAR. Its real blocks were only 0.04% full that day, so
any guess about a full block would mean multiplying a tiny sample by about 2,500. A number like that
would say more about how quiet NEAR was than about what it can do.

---

## 7. Would more shards make NEAR faster? (withdrawn estimate)

An earlier version of this document estimated that NEAR could reach 372 payments per second with 10
shards, which is how many the real network has. **That estimate was withdrawn** and should not be used.

It assumed that the payments were spread over the shards. They were not. A stablecoin on NEAR is run
by one program (a contract), and that program lives on one shard, so every payment had to be processed
there. Adding shards does not help with that. This is an important finding for remittances, since most
of them would probably use one stablecoin: **with a single stablecoin contract, NEAR's sharding adds no
extra capacity for processing payments.**

---

## 7b. Which network the decision rule picks

The study decided how it would choose a winner on 7 August 2026, before testing. The recommended network is the
one with the highest sustainable throughput at $200, as long as its p95 is under 10 seconds and its
cost is under $0.10 per payment at that same load.

| | Sustainable at $200 | p95 at that load | Cost | Outcome |
|---|---|---|---|---|
| **Polygon Edge** | **200 per second** | **4.77 s** | **$0.0006** | **Meets every condition** |
| NEAR | 150 per second | 19.20 s | $0.000366 | Too slow |
| Lightning | Unknown | Unknown | $0.0523 | Cannot be ranked |

**The rule picks Polygon Edge.** NEAR is ruled out by its waiting time, and this happened at every load
that was tested, even the lightest:

| Offered (per second) | Polygon Edge p95 | NEAR p95 |
|---|---|---|
| 10 | 4.16 s | 12.76 s |
| 25 | 4.17 s | 12.33 s |
| 50 | 4.22 s | 12.43 s |
| 100 | 4.25 s | 13.18 s |
| 150 | 4.38 s | 19.20 s |
| 200 | 4.77 s | 57.85 s |

There are some limits to this conclusion, and they should be mentioned along with it:

- **It depends on the 2-second blocks.** With faster blocks, NEAR might pass. A first look with
  1.2-second blocks gave a p95 of 8.20 seconds, which is under the limit, but only two of those tests were
  usable and the rules ask for five. So the fair way to say it is that Polygon Edge wins under the
  conditions that were tested.
- **NEAR wins on price.** It is a little cheaper per payment, even though both are far below the
  limit.
- **Polygon Edge is no longer maintained.** Its code was archived in December 2024, so it no longer
  gets security fixes. The paper deals with this by suggesting a similar, maintained program.
- **Lightning was not beaten.** It could not be ranked at all, because two of the three numbers that
  the rule needs have never been measured by anyone.
- **NEAR was tested small.** It had 4 shards and 2 validators in each, while the real one has 10 shards
  and 422 validators.

---

## 8. What this study cannot tell you

- **What it costs at each end.** Turning cash into digital dollars, and back into local money, was
  not measured. Most of the cost of a remittance today is probably there.
- **How it would connect to banks.** The paper proposes a design for SWIFT and national bank payment systems, but the
  design was never built.
- **Whether people would use it.** In El Salvador, only about 0.7% of remittances arrive through
  crypto wallets, even after years of government support. That is a question of trust more than speed.
- **Whether sharding works in general.** Only one sharded network was tested, and it was a small one.

---

## 9. Where each number comes from

| Numbers | Source |
|---|---|
| Polygon Edge | [POLYGON_ANALYSIS.md](POLYGON_ANALYSIS.md), `analysis/paper_tables.py` |
| Polygon Edge above 300 per second | [POLYGON_RPC_BOTTLENECK.md](POLYGON_RPC_BOTTLENECK.md) |
| NEAR | [NEAR_ANALYSIS.md](NEAR_ANALYSIS.md), `analysis/paper_tables.py` |
| Lightning's success rates | Waugh and Holz (2020), arXiv:2006.14358 |
| Lightning's cost | [LIGHTNING_ANALYSIS.md](LIGHTNING_ANALYSIS.md), section 3 |
| Lightning's other published figures | [LIGHTNING_EVIDENCE.md](LIGHTNING_EVIDENCE.md) |
| Comparison with the real networks | `analysis/calibration.py` |
| Every test that was left out | `data/clean/exclusions.log` |
