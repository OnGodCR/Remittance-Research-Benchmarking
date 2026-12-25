# Polygon Edge (sidechain): full results

A sidechain is a separate, faster blockchain that payments are moved onto. This document explains how
Polygon Edge was tested, what happened, and how far the results can be trusted. The software was
Polygon Edge v1.3.2, which is its final release (January 2024). Its code was archived in December 2024, so
nobody maintains it anymore.

The results are based on 155 tests: 140 with everything working, and 15 where computers were taken
offline on purpose. Another 56 tests were left out by the rules, which is explained in section 8. All
numbers come from `data/clean/all_runs_clean.parquet` unless the text says otherwise.

---

## 0. The main findings

1. **Polygon Edge kept up with 200 payments per second at $200, with no failures.** The waiting time
   barely changed on the way there. The typical payment took 3.19 seconds at 10 per second and 3.43
   seconds at 200 per second (section 2).
2. **A payment costs about $0.0006.** That is around 167 times less than the $0.10 limit the study set.
   It also means that making the blockchain part even cheaper would barely help a family, because
   the rest of the cost is somewhere else (section 4).
3. **The size of the payment does not matter.** Sending $500 takes the same work as sending $10
   (section 3).
4. **With everything working, no accepted payment was ever lost.** At 300 per second some payments
   were turned away, but every payment that the network accepted did settle. Once validators started going
   offline this was no longer true (sections 2 and 5).
5. **Losing a computer hurts a lot when the network is busy.** It cost 0.8% of the throughput at 100
   payments per second, but 26.1% at 200 (section 5).
6. **The 300 per second result was held back by the way it was measured.** This was found later, and
   it has [its own document](POLYGON_RPC_BOTTLENECK.md).

---

## 1. How it was tested

The network had four validators, which are the computers that run the blockchain and agree on each new
block. Each one was in a region that sends or receives a lot of remittances:

| Validator | Location | Why it was chosen |
|---|---|---|
| 0 | Virginia | The United States sends more remittances than any other country |
| 1 | Mumbai | India receives more than any other country |
| 2 | Singapore | Stands in for Southeast Asia, including the Philippines |
| 3 | London | The United Kingdom sends a lot to South Asia |

Each machine had 8 processors and 32 GB of memory, which matches the minimum that Polygon publishes for real
validators. The disks were smaller than recommended (100 GB). The large disks are only needed to store years of
history, and a brand new network does not have any.

Several things were added to make the tests more like real life:

- The machines really were on different continents. They talked to each other over Google's own private network, so the
  distance was real, but the connection was cleaner than the public internet.
- To make up for that, extra delay and lost data were added between the validators. These values were assumed. They were
  chosen to be careful estimates, and they were not measured for these regions.
- About 88 unrelated payments per second ran in the background, which is close to what the real Polygon
  carried in August 2026 (79.6 per second).

Each test sent payments for 300 seconds, at random moments, the way unrelated people would. The first 10
seconds were thrown away because a network is still warming up then. A payment counted as settled once it was in a block, since a block on
Polygon Edge is final right away. If that took more than 60 seconds, the payment counted as failed. There were 4
payment sizes, 7 loads and 5 repeats of each, which makes 140 tests.

---

## 2. Results with everything working ($200 payments)

| Offered (per second) | Achieved | Lowest to highest test | Failed | Median | p95 | p99 |
|---|---|---|---|---|---|---|
| 10 | 9.9 | 9.7 to 10.2 | 0.00% | 3.19 s | 4.16 s | 4.40 s |
| 25 | 25.0 | 24.9 to 25.1 | 0.00% | 3.19 s | 4.17 s | 4.39 s |
| 50 | 50.0 | 49.5 to 50.4 | 0.00% | 3.20 s | 4.22 s | 4.46 s |
| 100 | 100.1 | 99.2 to 101.4 | 0.00% | 3.23 s | 4.25 s | 4.52 s |
| 150 | 150.3 | 149.5 to 151.0 | 0.00% | 3.31 s | 4.38 s | 4.70 s |
| **200** | **200.9** | 198.7 to 202.5 | **0.00%** | 3.43 s | 4.77 s | 6.35 s |
| 300 | 270.5 | 260.6 to 277.0 | 9.97% | 10.61 s | 24.26 s | 30.49 s |

(p95 is the time that 95% of payments beat, so it shows what the slowest 5% went through. p99 is the same for the
slowest 1%.)

**The sustainable throughput is 200 payments per second.** The rule for this was fixed before testing: a
network has to achieve at least 90% of the offered payments, and fewer than 5% can fail. At 300 per
second it achieved 90.2%, so it passed the first half, but 9.97% of the payments failed, so it did not
pass the second half.

The change between 200 and 300 is sudden. From 10 to 200 per second, the load went up twenty times and the median
waiting time only went up by about 7%. One step later it tripled. If only one load had been tested,
this would have been missed completely.

At 200 per second, Polygon Edge also passes both conditions for being recommended. Its p95 is 4.77 seconds (the
limit is 10), and its cost is far below $0.10.

### What "failed" means here

There are two very different ways for a payment to fail, and one percentage hides the difference:

| Kind of failure | What happened | How it is recorded |
|---|---|---|
| **Turned away** | The network's waiting line was full, so it refused the payment. Nothing was taken from the sender | `failed` |
| **Accepted, then stuck** | The network took the payment but did not settle it within 60 seconds | `timeout` |

In all 140 tests with everything working, only the first kind ever happened. This matters for
remittances. A payment that is turned away can simply be sent again, but a payment that is accepted
and never arrives leaves two people wondering where the money is. So the fair way to describe the 300
per second result is that the network settled about 270 payments per second and turned the rest away.

The size of the waiting line was left at the default setting. A longer line would probably have turned fewer payments away
and made them wait longer, so the exact 9.97% depends on that setting.

### The 300 per second result has a problem

All the payments in these tests went to one validator, and that same validator also answered every question
about whether a payment had settled. Later tests showed that this one computer was the part that could
not keep up. When the questions were spread over all four validators, a similar network with smaller
machines handled 300.4 payments per second with no failures.

So 270.5 is a true measurement of this setup, but it is not the limit of the design. An earlier version of this
document said that it was, and that claim was withdrawn on 19 August 2026. The main result of 200 per
second is not affected. The full story is in
[POLYGON_RPC_BOTTLENECK.md](POLYGON_RPC_BOTTLENECK.md).

---

## 3. The size of the payment does not matter

Before testing, the study predicted that the amount would make no difference on Polygon Edge. The
network charges for the computing work it does, and moving a larger number is not more work. The
results agree. These are the four sizes at 200 per second:

| Amount | Achieved | Failed | Average work per payment (gas) |
|---|---|---|---|
| $10 | 199.9 | 0.00% | 28,213 |
| $50 | 200.0 | 0.00% | 28,228 |
| $200 | 200.9 | 0.00% | 28,205 |
| $500 | 200.2 | 0.00% | 28,205 |

"Gas" is the unit that blockchains use for computing work. The averages are slightly different, but the
amount is not the reason. A payment needs a bit more work the first time an account is used in a block,
and some tests happened to have more of those. When only the most common kind of payment is compared, the
four sizes are between 27,464.6 and 27,476.6 gas, a difference of 0.044%.

At 300 per second the failure rates were 9.79%, 8.51%, 9.97% and 12.85% from the smallest amount to
the largest. They do not rise steadily with the amount, and they come from the network being overloaded.

This result is useful for the comparison with Lightning, where larger payments fail much more often.
Since the amount changes nothing here, that pattern has to come from Lightning's design.

---

## 4. What a payment costs

The fees on a private network are whatever its owner sets them to, so they do not say anything about
the real world. This study measured the computing work instead, because that is the same on the real network,
and multiplied it by real prices.

A successful payment used 28,613 gas on average (the median was 27,465). There were three levels, depending on
whether the accounts had just been used:

| Gas | Share of payments | Why |
|---|---|---|
| About 27,465 | 78.6% | Both accounts had been used a moment ago |
| About 31,665 | 15.5% | One of the accounts had to be looked up first |
| About 35,865 | 5.9% | Both accounts had to be looked up |

The prices were taken from PolygonScan on 9 August 2026. One unit of gas cost 270.927 Gwei (a Gwei is
a billionth of a POL, which is Polygon's own coin), and one POL cost $0.0774.

```
28,613 gas × 270.927 × 10⁻⁹ POL × $0.0774  =  $0.0006
```

**A payment costs about $0.0006.** With the prices from 12 August it is $0.000589, which is nearly the
same. The United Nations wants a $200 transfer to cost at most $6 in total, and this is about 0.01% of
that. So settling the payment is almost free, and the real cost of a remittance is in the fees and exchange
rates at each end, which this study did not measure.

---

## 5. What happens when validators go offline

In another 15 tests, one validator at a time was turned off for 15 to 45 seconds, with 20 to 60 seconds
between outages. Validator 0 was never turned off, since it was the one receiving the payments.

| Offered (per second) | Everything working | With outages | Lowest to highest test | Throughput lost | p95 with outages |
|---|---|---|---|---|---|
| 100 | 100.1, 0.00% failed | 99.4, 0.76% failed | 98.8 to 100.0 | **0.8%** | 17.51 s |
| 200 | 200.9, 0.00% failed | 148.4, 26.11% failed | 122.3 to 173.0 | **26.1%** | 43.62 s |
| 300 | 270.5, 9.97% failed | 156.2, 48.03% failed | 93.2 to 203.0 | **42.2%** | 51.31 s |

**The damage depends on how busy the network is.** Three out of four validators are enough to keep
agreeing on new blocks. When there is room to spare, the network barely notices that one is missing. When it is already
full, there is nothing left to absorb the problem.

For remittances this is the worst possible combination, because the busiest days (paydays and holidays) are also the
days when something is most likely to break. A network that is planned around the 200 per second result could
lose about a quarter of its payments the first time a computer restarts on a busy day. This is why the
paper's design plans for about 100 per second and keeps the rest as spare room.

### The more serious kind of failure

With validators going offline, some payments were accepted and then got stuck:

| Offered (per second) | Turned away | Accepted, then stuck |
|---|---|---|
| 100 | 0.76% | 0.00% |
| 200 | 25.09% | **1.04%** (3,042 payments) |
| 300 | 46.87% | **1.13%** (4,902 payments) |

This adds up to 7,944 payments, or 0.91% of these tests. With everything working, there were none. A
remittance company would have to track each of these down, because the sender has a reference number and the
recipient has nothing.

### The results vary a lot

At 300 per second, five tests with the same settings achieved anything from 93.2 to 203.0. The outages
happened at random times, and an outage in a quiet moment does less harm than one in a busy moment. Anyone
who had only run one test could have reported either number. This is why every test was repeated five times.

### These outages were much harsher than real life

| | This study | The real Polygon |
|---|---|---|
| Validators | 4 | About 100 |
| Losing one removes | 25% of the network | About 1% |
| Time with a validator offline | 49.2% | They are expected to be online 99.9% of the time or more |
| Capacity missing on average | About 12% | About 0.1% |
| Punishment for being offline | None | They can lose money |

That makes the test roughly 120 times harsher than the real network. (Earlier documents say about 130 times. That was
worked out from the first 43 minutes of outages, when the share was slightly higher.) With only four validators this could not be
avoided, since turning off one already removes a quarter of the network. The results show how sensitive the design is
to losing a computer, and they should not be used to predict the real Polygon.

---

## 6. Is this enough for remittances?

If all the remittances in the world were $200 transfers, there would be about 140 to 150 per second on average,
and perhaps 200 to 300 per second on the busiest days. Polygon Edge:

- handles the average easily, in under 5 seconds for 95% of payments
- is right at the bottom of the range for busy days
- loses about a quarter of its throughput at its limit when validators are unreliable

---

## 7. Mistakes that were found and fixed

These are listed so that anyone can see how the results changed. Most of them looked like interesting
findings at first and turned out to be problems with the measuring.

| What it looked like | What it really was |
|---|---|
| Every payment failed | The measuring program did not understand Polygon Edge's blocks and rejected them |
| A limit at 100 to 150 per second | The measuring program was falling behind and made waiting times look 5.5 times longer |
| 300 per second with no failures | The early tests only lasted 60 seconds, which was too short for the problems to show up |
| A cost of $0.00075 per payment | It was calculated from the setup phase, where every account was new and needed more work |
| 10 repeats of some tests | After Google took machines back, the tests started over and 22 of them ran twice with the same random timing. The copies were removed |
| 270 per second as the limit of the design | One computer was answering every question about payments (section 2) |
| Validators offline 51% of the time | That was only the first 43 minutes. Over all 15 tests it was 49.2% |
| Average gas of 28,538 and 26.13% failed at 200 per second with outages | Small calculation differences. The payment records give 28,613 and 26.11% |

An earlier version of this document also said that the gas price used here was unusually high, which
would have made the cost a careful overestimate. Nothing in the study supports that, so the claim was
withdrawn.

The lesson from this is simple. A result that looks bad but believable has to be checked just as carefully as a result that
looks too good. Every one of these was found by going back to the payment records.

---

## 8. What was left out, and why

Of the 211 tests that were collected in the main study, 155 are in the results. The other 56 were left out:

| Left out | Tests | Reason |
|---|---|---|
| Setup and trial tests | 34 | They were never meant to be results. The rules exclude them from the start |
| Accidental copies | 22 | The same test run twice with the same random timing. The first one was kept |

The first 10 seconds of every test were also removed, which is 250,204 payments. Nothing was deleted, so
all of it is still in the raw data with a flag. The reason for each one is in
`data/clean/exclusions.log`.

---

## 9. What was never tested

- **The limit on full-size machines.** The corrected limit was measured on smaller ones.
- **How long recovery takes.** It was planned, but it was not measured.
- **A longer waiting line.** It was tried, but the overloaded validator got in the way
  ([section 7 here](POLYGON_RPC_BOTTLENECK.md)).

---

## 10. How to describe these results correctly

1. They come from a controlled test with some realistic conditions added. They are not a copy of the real
   Polygon network.
2. The software is no longer maintained, and this should always be mentioned.
3. Only settling the payment was measured. Changing currencies at each end was not.
4. "10% of payments failed" is misleading for the tests with everything working. Those payments were turned away and
   never taken. Only the tests with outages had payments that were accepted and then got stuck.
5. The outage tests show sensitivity, and they are not a prediction.
6. Polygon's own marketing has mentioned about 3,800 payments per second. That is a company claim, so it
   should not be compared with these measurements as if it were one.
