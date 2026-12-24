# What published research says about Lightning

Since this study could not measure the real Lightning Network itself, its Lightning numbers come from other
people's work. This document lists what was found, what each number really means, and what nobody has measured yet. The
search was done on 18 August 2026, and every source below was opened and checked.

---

## 1. Lightning cannot be ranked against the other two

The study compares networks by the number of $200 payments per second they can handle. **No published number like that was found for
Lightning**, after looking for one in three different ways.

There is a reason for this. Polygon Edge and NEAR both produce blocks, so anybody can count the payments in them. Lightning has no
blocks. Its payments happen privately inside thousands of channels, and many of those are not even
listed publicly. There is nowhere to stand and count.

A few published numbers look like an answer, but they measure something else:

| Number | What it really is | Source |
|---|---|---|
| About 2.5 payments per second (August 2023) | How many payments people were making. It says nothing about how many would fit | River, Lightning Report 2023 |
| 483 payments at the same time per channel | A limit written into Lightning's rules. It is not a speed | BOLT #2 (the Lightning rulebook) |
| 29.4 per second directly, 12.1 with one stop in between | One old test with no date and no explanation of how it was done | dgarage/LightningBenchmarks |

---

## 2. A wrong number in this project's older documents

Older documents here say that Waugh and Holz measured 6,010 nodes and 19,644 channels. Those numbers are not in their
paper at all. What it does say is that the network had between **4,826 and 4,950 nodes** and between **31,400 and 31,800 channels**
from 3 to 25 November 2019.

This study's private network had 51 channels, so the real one had about **620 times** more, and not 385 times as the older
documents say. The wrong numbers probably came from the website 1ML. On 18 August 2026 it listed 20,004
channels, while mempool.space (another website that tracks Lightning) listed 33,313 on the same day. 1ML does not say when its numbers were
collected, so it is hard to know which one is right.

---

## 3. Is research from 2019 still useful in 2026?

| | November 2019 | 18 August 2026 | Change |
|---|---|---|---|
| Nodes | 4,826 to 4,950 | 16,442 | About 3.4 times more |
| Channels | 31,400 to 31,800 | 33,313 | About 6% more |
| Bitcoin in public channels | About 827 | 3,852 | About 4.7 times more |

There are barely more channels than in 2019, but the average channel holds about 4.4 times more bitcoin. The number of channels
was much higher for a while. It went up to 82,825 in March 2022 and has fallen by about 60% since then. The money is also concentrated in very few places: the
top 100 nodes, which is 0.6% of them, hold 76.2% of it. (That share was calculated for this study from the
mempool.space list.)

**So the 2019 research can still be used, with some care.** The main reason payments failed back then was that channels did
not have enough money in them. Channels hold more now, and Lightning has also learned to split a payment over several routes. Payments probably
succeed more often today than they did in 2019. But larger payments should still fail more often than
small ones, since the reason for that has not gone away.

It is also still a real problem for remittances. A typical public channel holds 2,042,100 satoshis, so a $200 payment takes up about 15% of it. Every
channel on the route needs to have that much available, and in the right direction.

---

## 4. How often payments succeed

These are the results from Waugh and Holz (Table I in their paper). They tried to reach 4,626 nodes:

| Amount | Payments that worked | Nodes reached at least once |
|---|---|---|
| $0.01 | **71.92%** | 35.24% |
| $1 | 57.82% | 35.19% |
| $5 | 44.06% | 25.66% |
| $10 | 44.15% | 33.72% |
| $50 | 30.93% | 9.22% |
| **$100** | **17.30%** | 4.82% |

There are three limits to keep in mind:

1. **They stopped at $100.** No measurement at $200 or $500 was found, from any year.
2. **They only tried each payment twice.** Real wallets try more often, so real users would see better results than
   this.
3. **There is no margin of error.** The measurements were made once, so nobody knows how much they would change.

No newer study that tests different payment sizes was found.

**About the 99.7% number.** A company called River reported that 99.7% of its 308,000 Lightning payments succeeded in August 2023. That should not be compared with the 17.30%
above. River is one very well-connected company sending mostly small payments to partners it already works with. Its report also has a
number that is closer to what others would see: 2.63% of the payments it passed on for other people failed.

---

## 5. How long payments take

Waugh and Holz did not measure waiting times. These studies did:

| Result | How it was measured | Source |
|---|---|---|
| Median of **13.12 s**; 40% took under 10 s and 10% took over 30 s | 7,659 test messages on the **real network**, November 2019 | Blockstream (C. Decker) |
| Median of **3.36 s** (3.93 s without the ones that ended in an error) | 8,256 test messages on Bitcoin's **test network**, February 2020 | Tikhomirov et al., arXiv:2004.00333 |
| About 1 s more for each stop; the amount makes no difference | Small tests on the **test network** and on local computers | Nisslmueller et al., ICISSP 2020 |

The first two use test messages that are built to fail when they arrive. This means they measure how long it takes to reach somebody, and they do not
measure how long it takes to finish a payment.

Their results are very different (13.12 against 3.36 seconds) because they come from different networks and count different things. Only the first one
is from the real network. This document used to call the second one a real-network study as well, which was
corrected on 24 December 2026.

**Nobody has published a p95 or p99** (the waiting time of the slowest 5% or 1%). The study's rule for recommending a network needs
the p95, so Lightning cannot be judged by it.

---

## 6. What payments cost

- **The cost of opening a channel is usually left out.** Béres, Seres and Benczúr (arXiv:1911.09432) say in their paper that they give no estimate for it. This study does not
  either. River estimated that about 53 Lightning payments were made for every channel that was opened or closed on the
  blockchain, so the cost is spread thinly, but it is not zero.
- **Fees might be low because the money in the channels is not earning anything.** The same paper calculated what the two largest nodes would have to charge to earn 5% per year on the money
  locked in their channels. Fees would have to be about 1,240 times higher for one of them (LNBIG) and about 1,680 times higher for the other
  (ACINQ). This is a calculation and not a measurement, but it suggests that Lightning's low fees might not last.
- **Fees have come down a little.** On 18 August 2026 the typical fee was 0.0101% of the amount (101 parts per million). This study used
  0.0165%, which was the number from 1ML on 10 August.
- **These are advertised fees.** No measurement of the fees that people really pay was found.

---

## 7. What nobody has measured, and numbers to avoid

As far as this search could find, nobody has published:

- how many payments per second Lightning can handle
- how often a $200 or $500 payment succeeds
- a p95 or p99 waiting time
- a margin of error for any Lightning success rate
- the fees that people actually pay
- how Lightning performs between any two specific countries

**These four numbers show up online, but should not be used:**

1. "About 80% success for $500 and more, about 50% for $5,000 and more." No original source was found.
2. "Stadelmann (2023) found success rates as low as 50%." The paper is real, but it does not say that.
3. "A typical payment takes 8.6 seconds." This is repeated a lot (LnRouter, 2022), but nobody explains how it was measured.
4. "237,000 payments with 99.94% success" from a company called Voltage. It could not be checked.

---

## 8. Is Lightning used for remittances today?

- **El Salvador** made bitcoin an official currency, but only 0.70% of its remittances came through crypto wallets from January
  to April 2026. That number covers every kind of crypto, so the share for Lightning alone is not known.
- **People mostly chose not to use it.** A study of 1,800 households in El Salvador (Alvarez, Argente and Van Patten, *Science*, 2023) found that only 3% of the people who downloaded
  the government's wallet had received a remittance in bitcoin. The reasons were trust, privacy and liking cash. Speed
  was not one of them.
- **Chipper Cash**, an African payment company, says that half of its bitcoin payments use Lightning, but it does not publish how well they work.
- **River** says that remittances were not a big reason for Lightning's growth. Games, tips and streaming were.

So there are companies using Lightning for remittances, but there is no published evidence of how well it works for them.

---

## 9. What this means for the comparison

The rule that picks a recommended network needs three numbers: the throughput at $200, the p95 waiting time and the cost. For Lightning, the first two
do not exist, and the third is an estimate. This is why the study ranks Polygon Edge and NEAR and describes Lightning separately.

This says something about Lightning too. A company that wants to build a remittance service has to know what it can promise its customers. For Lightning, some of the
most basic numbers have never been published, whether the network is fast or not.
