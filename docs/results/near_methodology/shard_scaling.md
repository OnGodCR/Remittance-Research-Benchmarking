# Can a test with 4 shards say anything about a network with 10?

The real NEAR has 10 shards and 422 validators (as of 12 August 2026). This study's network had 4 shards and 8 validators. This document
explains why it was smaller, how the study first tried to make up for that, and why that attempt was withdrawn.

> **The estimate from this method was withdrawn on 14 August 2026.** It said that NEAR would reach about 372 payments per second with
> 10 shards. Please do not use that number. The method is described below so that readers can see what went wrong.

---

## 1. Why there were only 4 shards

The study's own rule was to have at least 2 validators for each shard. With 10 shards, that means 20 validators with 8 processors each, or 160 processors in
total. Google Cloud only allowed 96, and requests for 120, 136 and 144 were all turned down.

There is a second difference. The real NEAR has 10 validators in each shard and this network had 2. This is a big part of why the outage tests
hit NEAR so hard ([adversarial_arm.md](adversarial_arm.md)).

## 2. The first idea

On NEAR, every account belongs to one shard. If a payment goes from one shard to another, it needs an extra step, and that costs
more time and work. With more shards, more payments have to cross:

| Shards | Payments that cross between shards |
|---|---|
| 4 (this study) | 75.0% |
| 6 | 83.3% |
| 8 | 87.5% |
| 10 (the real NEAR) | 90.0% |

So the idea was to measure both kinds of payments separately, and then mix them in the right amounts for 10 shards.

## 3. The method

If `same` is the cost of a payment that stays on one shard, and `cross` is the cost of one that does not, then the average with `S` shards would be:

```
average cost = (1 ÷ S) × same  +  ((S − 1) ÷ S) × cross
```

The throughput would then go up with the number of shards, after a small correction because more payments have to cross. This is where the 372 came from.

## 4. What was wrong with it

The method assumes that every shard does part of the work. For this kind of payment, that is not true.

A stablecoin on NEAR is run by a contract, which is a program that lives on one shard. Every payment with that stablecoin has to be processed there, no matter which shards the
sender and the receiver belong to. The other three shards helped to accept payments, but none of them ever processed one. So when the network reached 150 payments per
second, that was the limit of **one** shard. Adding six more would not have changed it.

There was a second mistake. The study sorted payments by whether the sender and the receiver were on different shards. But a payment never goes to
the receiver's shard, because the receiver's balance is stored inside the contract. What matters is whether the sender is on the
same shard as the contract.

**What to say instead:** when a stablecoin is run by a single contract, adding shards to NEAR does not let it handle more payments. That is
an important result for this paper, since a remittance system would most likely use one stablecoin.

## 5. What is still true

- The network in this study was much smaller than the real one, and that should be mentioned with every NEAR result.
- The column `route_hops` in the data says whether the sender and the receiver were on different shards (`1` for yes, `0` for no). It does
  not say where the payment was processed.
- About three quarters of the payments did cross from the sender's shard to the contract's shard, which takes extra time.
- Splitting a stablecoin over several contracts might spread out the work. That was not tested, and it would also split up the money.

## 6. The code

`analysis/shard_scaling.py` still contains the method. It refuses to make an estimate when the network never reached its limit, because it would only be multiplying the load that was
offered. It is kept for the record and is not used for anything in the paper.
