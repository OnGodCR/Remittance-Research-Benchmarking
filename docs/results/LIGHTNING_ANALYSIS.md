# Lightning Network (off-chain): what was done and what it showed

The Lightning Network lets two people lock some bitcoin into a shared "channel" and then pay each other
as often as they want. The blockchain only records when the channel opens and closes. If two people do not have a
channel together, a payment can travel through other people's channels to get there.

This document is not built like the ones for Polygon Edge and NEAR, and section 1 explains why. The short version is
that Lightning's reliability numbers come from published research, and only two things come from this
study's own Lightning network: the length of the routes (used to estimate the cost) and a few waiting times that are only an
illustration. The published research is covered in more detail in [LIGHTNING_EVIDENCE.md](LIGHTNING_EVIDENCE.md).

---

## 1. Why this study does not report its own Lightning results

A private Lightning network was built, using LND v0.18.3-beta on top of Bitcoin Core 27.1. It had 20 nodes (computers) and 51
channels. The problem is how small that is:

| | Real network, November 2019 (Waugh and Holz) | This study's network |
|---|---|---|
| Nodes | 4,826 to 4,950 | 20 |
| Channels | 31,400 to 31,800 | 51 |

That is about 620 times fewer channels. On Lightning, a payment needs a route where every channel has
enough money on the right side. With more channels there are more possible routes, and a payment is more likely to work. A tiny network has very few, and no better machine or extra
week of work could have changed that.

**Why this was not a problem for Polygon Edge.** On Polygon Edge, every validator processes every
payment. Four validators have to do the same work as a hundred, so a small network can still say something about a large one. On Lightning, each channel only
carries its own payments, so the network's capacity is all of its channels added together. A result from 51 channels only describes those
51 channels.

This decision was written into the amendment log on 10 August 2026 (amendment 5), before any Lightning results were reported.

> **A corrected number.** Until 18 August 2026, this project said that the real network had 6,010 nodes and 19,644
> channels, and that this came from Waugh and Holz. Their paper does not contain those numbers. They most likely came from 1ML, a website that lists Lightning
> channels. Older documents therefore say "385 times fewer" when it should be about 620 times.

---

## 2. What the published research found

F. Waugh and R. Holz sent test payments through the real Lightning Network in November 2019 (arXiv:2006.14358):

| Payment size | Payments that worked | Destinations reached |
|---|---|---|
| $0.01 | 71.92% | 35.24% |
| $1 | 57.82% | 35.19% |
| $5 | 44.06% | 25.66% |
| $10 | 44.15% | 33.72% |
| $50 | 30.93% | 9.22% |
| $100 | **17.30%** | 4.82% |

**The larger the payment, the less likely it is to work.** This is the most important Lightning finding for remittances,
since those are usually around $200.

The two columns are easy to mix up. The first is the share of payments that worked. The second is the share of the
network's nodes that could be reached at least once. An early draft of this project used "about 35%" as the success rate for small payments, which
was really the second column. This was corrected on 10 August 2026.

**Nothing above $100 was measured.** This study's main payment size is $200, so there is no real number for it. It is
reasonable to expect it to be worse than at $100, but that is a guess and should be called one.

---

## 3. What a payment costs

This is the one Lightning result that uses this study's own network. The idea is the same as for the other two: measure the part that
is real, and then use prices from the real world.

**What could not be used.** The private network's fees were whatever its software was set to by default, so reporting them would only have been reporting a
setting. What the network does show is how many channels a payment passes through (called "hops").

| Amount | Payments | Tests | Average hops | Hops that charge a fee |
|---|---|---|---|---|
| $10 | 116,609 | 28 | 2.603 | 1.603 |
| $50 | none | 0 | | |
| $200 | 2,162 | 3 | 2.571 | 1.571 |
| $500 | 3,305 | 2 | 2.772 | 1.772 |

The first hop is the sender's own channel, so it is free. This is why the last column is always one lower.

**The prices.** On 10 August 2026, 1ML listed a typical fee of 0.449584 satoshis per hop plus 0.0165% of the amount
(165 parts per million). A satoshi is the smallest unit of bitcoin. One bitcoin cost $64,803.

```
fee per hop = 0.449584 + 0.000165 × amount in satoshis
total fee   = fee per hop × hops that charge a fee
```

| Amount | Fee | Share of the amount |
|---|---|---|
| $10 | $0.0031 | 0.031% |
| $50 | $0.0134 (not measured) | 0.027% |
| **$200** | **$0.0523** | 0.026% |
| $500 | $0.1467 | 0.029% |

The $50 row was calculated with the hops from $200, because $50 was never tested on Lightning. It should not be used as a result.

### What this shows

1. **A $200 payment costs about 87 times more on Lightning than on Polygon Edge** ($0.0523 against $0.0006). And
   this is only the routing fee.
2. **Lightning gets more expensive as the amount goes up, and Polygon Edge does not.** At $500, the Lightning fee is above the $0.10 limit that this
   study set for a recommended network.

### What to be careful about

- The $200 and $500 rows are based on 3 and 2 tests, and the study's own rules ask for 5. It is certain that the fee grows with the amount, since that is how
  Lightning charges. The exact numbers are less certain.
- Routes on the real network are probably longer than on a network with 20 nodes. That would make the real cost higher.
- The cost of opening a channel is not included, and neither is the money that has to stay locked inside it.
- Older versions of this table have slightly different numbers. The $10 row used to include 17 tests that had been thrown out and one that never
  finished. That was corrected on 24 December 2026. Before 12 August, one average route length was used for every
  amount.

---

## 4. Waiting times from the private network (illustration only)

These numbers describe a small test network. They should always be labeled as "small-scale, illustrative" and should not be put next to the
Polygon Edge and NEAR numbers.

| | Median | Average | p95 | p99 | Failed |
|---|---|---|---|---|---|
| $200 payments at 10 per second | 1.510 s | 1.897 s | 3.555 s | 3.997 s | 1.19% |

They come from two 60-second tests with 924 payments in total. Typical tests of Lightning report faster payments than this. That is
because most of them keep every computer in one place, while these payments really had to cross an ocean.

The cost of opening a channel was supposed to be measured as well, but the network was deleted before that happened.

---

## 5. What the private network was still good for

It did not produce a reliability result, but it did show clearly why nobody can measure Lightning's throughput on a small copy. Its
capacity is all of its channels added together, so it depends on how much money people have put into it. Polygon Edge's capacity depends on
how its software works. Those are two different kinds of numbers, and placing them side by side as if they were the same would not be fair to either.

---

## 6. Mistakes that were found and fixed

Each of these gave a believable number that was wrong:

| What it looked like | What it really was |
|---|---|
| Lightning stops at 25 payments per second | Too many payments were sent to one node that had almost no money in it |
| 71% of payments fail | The script that moved money back to where it was needed only waited one second before checking whether it had worked, so it gave up too early |
| At least 28.6% of payments always fail | Three of the seven receivers had run out of room to receive money |
| Each repeat gets worse | Clearing what the software had learned about good routes was tried as a fix. It made things much worse, so it was undone |

---

## 7. How to describe Lightning correctly

1. This study's own throughput and failure numbers for Lightning are not findings. The reliability comes from Waugh and Holz.
2. The 35% is the share of nodes that could be reached. It is not a success rate.
3. Success rates for $200 and $500 have never been measured.
4. Using bitcoin is not a big exchange rate risk here, because the money is only bitcoin for about a second. The larger issue is the cost of
   changing money into bitcoin and back, which was not measured.
5. Lightning's capacity should not be compared directly with Polygon Edge's.

---

## 8. Where the data is

All 51 Lightning tests (317,911 payments) are still in the raw data. None of them are in the clean file, since that only
holds data that the results are built from. The reasons are listed in `data/clean/exclusions.log`.

---

## 9. What was left for later

Lightning testing was closed on 10 August 2026. One idea was saved for the future: testing whether it helps to put
most of the money into a few well-connected nodes, since real remittance companies would probably do that for their busiest
countries.
