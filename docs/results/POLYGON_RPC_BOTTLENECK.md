# Why Polygon Edge looked slower than it is

In the main tests, Polygon Edge achieved 270.5 payments per second when 300 were offered, and 9.97% of
them failed. It was easy to believe that this was the limit of the network. This document explains
how that turned out to be wrong, what the limit looks like once the problem is fixed, and why the
new number has to be used carefully.

Everything here was measured on 19 August 2026 on a second Polygon Edge network. It was built the same way as the first, but its four
validators (the computers that run the blockchain) had 4 processors each and not 8. You can recalculate the
tables in sections 5d and 5e with `.venv/bin/python -m analysis.paper_tables --only polygon-limit rule-change`.

**The short version:**

- One computer was answering every question about whether payments had settled, and it could not keep up.
  The blockchain itself was mostly idle.
- With the questions spread over all four computers, the network achieved 300.4 payments per second
  with no failures.
- By the study's throughput rule, the limit in that setup is 340 per second. But payments were very slow at that load,
  and the five tests behind it only count under a rule that was changed after the study began.
- The study's main result for Polygon Edge is still 200 per second.

---

## 1. What the test was supposed to be about

The plan was to answer a completely different question. Polygon Edge keeps a waiting line for payments that have
not been put into a block yet, and the study had left its length at the default setting. A fair
objection is that a longer line might have given a better result. So the plan was to test the same network
with the normal line and with one eight times longer.

This did not work. At 300 payments per second, the program that sends the payments kept falling behind
its own schedule, and most of those tests were thrown out (7 of 10 in the first attempt). Giving that program's machine twice as many
processors did not change anything. That was a sign that the problem was somewhere else.

## 2. Finding the real problem

During a live test at 300 per second, all the machines were checked at the same moment to see how busy
they were:

| Machine | Its job | How busy | Open connections |
|---|---|---|---|
| Validator 0 | Runs the blockchain **and answers every question** | **84.1%** | 540 |
| Validator 1 | Runs the blockchain | 9.0% | 0 |
| Validator 2 | Runs the blockchain | 8.5% | 0 |
| Validator 3 | Runs the blockchain | 14.0% | 0 |
| Sending machine | Sends the payments | 12.4% | 540 |

## 3. What this means

The three validators that only ran the blockchain had almost nothing to do. The one that also answered
questions was close to its limit. The sending machine, which had been blamed at first, was nearly idle. It only fell
behind because it was waiting for answers.

Two things put all of that work on a single computer:

1. Every payment was sent to validator 0.
2. Validator 0 was also the only one asked whether payments had settled. This version of Polygon Edge
   cannot give the details of a whole block at once, so the program had to look up each payment in a new block
   separately. At 300 payments per second, that is about 300 extra questions every second on top of the payments.

(Until 24 December 2026, this document said that every waiting payment was asked about again and again, which would be
thousands of questions per second. The program's code shows that each payment is only looked up once, after its block appears.
The 84% reading and the results are not affected by this.)

## 4. Why this affects the main results

The main tests used the same setup, with one computer receiving every payment and answering every
question. That computer had 8 processors in the main tests and only 4 here, but both networks stopped at almost the same point
(270.5 and about 275 per second). If the blockchain had been the limit, better machines should have helped.

So the 270.5 is a real measurement of that setup, but it does not describe the limit of the sidechain design.

One detail is important for anyone quoting this. The 84% reading comes from this second network. Nobody measured
how busy each computer was during the main tests, so for those the same problem is a conclusion and not a direct
observation.

## 4b. Signs of the same problem in the main tests

The main tests did have a warning sign. The delay of the sending program (how late it sent a payment compared with
its schedule) was much worse at 300 per second:

| Offered (per second) | How much the delay grew during a test | Typical worst delay (p95) |
|---|---|---|
| 200 | 0.0 ms | 63.8 ms |
| 300 | 0.6 ms | **562.8 ms** |

At 300 per second the program was more than half a second late, but it was late by the same amount the whole time. The final rule
only throws out a test if the delay keeps growing, so these tests were kept. They were not changed afterwards, since
changing a rule because of the tests it would remove is exactly what the locked rules are there to prevent.

## 5. The test that settled it

The solution was simple. The same network was tested again a few minutes apart, and the only thing that changed was where the
questions about payments went. In one version they all went to one validator, and in the other they were spread
over all four. The payments themselves were still all sent through validator 0 in both versions.

## 5b. The first result

The first attempt was one test of each kind, at 300 per second:

| Questions answered by | Achieved | Failed | Growth in delay | Usable? |
|---|---|---|---|---|
| 1 validator | 274.9 per second | 8.3% | 228.6 ms | No |
| 4 validators | 290.5 per second | 3.1% | 0.3 ms | Yes |

This was also the first time that the load was pushed past 300. Polygon Edge collapsed, going from about 290 per second
to under 100 at the highest load. Up to then, this project had said that Polygon Edge slows down gently while
NEAR collapses. That claim was withdrawn the same day, because it was about a range that had never been tested.

## 5c. Is the network getting slower as it grows?

A blockchain gets longer with every block, so it might slow down over time. Three tests at 400 per second
seemed to show this (241.3, then 232.2, then 173.7). But the tests at 500 per second, which ran in between, stayed steady (145.9, 155.1,
146.8). If the length of the chain were the reason, both should have dropped. The better explanation
is that 400 per second is right at the edge, where the network is unstable and the result is partly
luck.

This also means that results at the edge should be given as a range. An average would hide the fact that the same test can
turn out very differently.

## 5d. The full test, with 5 repeats

**First, a check at 200 per second.** Nothing is overloaded at this load, so both versions should give
the same answer. They did:

| Questions answered by | Usable tests | Achieved | Failed |
|---|---|---|---|
| 1 validator | 5 | 200.9 (198.7 to 202.5) | 0.00% |
| 4 validators | 5 | 200.9 (198.7 to 202.5) | 0.00% |

**Then at 300 per second:**

| Questions answered by | Usable tests | Thrown out | Achieved | Failed |
|---|---|---|---|---|
| 1 validator | 0 | 6 | No usable result | |
| 4 validators | 5 | 1 | **300.4 (298.3 to 302.2)** | **0.00%** |

With one validator answering, the sending program fell 272 to 709 milliseconds further behind during every test, and
the rule allows 50. With four, it stayed within 0.2 milliseconds.

**And above 300 per second, with four validators answering:**

| Offered (per second) | Achieved | Lowest to highest test | Failed |
|---|---|---|---|
| 300 | **300.4** | 298.3 to 302.2 | 0.00% |
| 400 | 209.8 | 166.0 to 236.2 | 47.4% |
| 500 | 141.2 | 134.6 to 153.0 | 63.8% |
| 600 | 110.0 | 101.0 to 119.9 | 69.3% |

At 600 per second, the network achieved only 37% of what it managed at 300.

## 5e. Where the limit is

The main tests stopped at 300 per second, because that was the highest load in the plan. Since 300 turned out to be
fine, another 20 tests were run to find where things actually start to go wrong:

| Offered (per second) | Achieved | Lowest to highest test | Failed (average) | Failed (worst test) | Median wait | p95 wait |
|---|---|---|---|---|---|---|
| 300 | 300.4 | 298.3 to 302.2 | 0.00% | 0.00% | 4.80 s | 9.03 s |
| **320** | **320.5** | 319.0 to 322.3 | **0.00%** | **0.00%** | 12.45 s | 28.62 s |
| **340** | **337.9** | 331.5 to 340.1 | 0.70% | 2.61% | 21.85 s | 53.00 s |
| 360 | 286.2 | 242.5 to 351.4 | 20.44% | 32.63% | 20.61 s | 56.92 s |
| 380 | 234.9 | 191.4 to 276.6 | 38.27% | 49.92% | 14.31 s | 55.50 s |

(The row for 300 comes from the tests in section 5d. The p95 wait is the time that 95% of successful payments beat.)

- **320 per second** is the highest load where every payment went through.
- **340 per second** is the limit by the study's throughput rule, which asks for at least 90% achieved and
  fewer than 5% failed.
- **360 per second** is unpredictable. One test achieved 351.4 and another only 242.5, with the same
  settings. Somebody who ran a single test here could have concluded almost anything.

## 5f. Two warnings about the 340 figure

Both of these were found on 24 December 2026, by going back through the payment records.

**Payments were slow.** The network was keeping up at 340 per second, but only just. The typical payment took almost 22
seconds, and one in twenty took more than 53 seconds. The study's rule for recommending a network asks
for a p95 under 10 seconds. Of the loads from 300 up, only 300 per second meets that. So the 340 figure says how
many payments fit through, and it should not be read as a load that somebody would want to run.

**The tests only count under the changed rule.** The original rule, from 7 August, threw out a test if the p95 delay of the
sending program was above 250 milliseconds. On 9 August it was replaced by the rule about growing
delay. Here is what the original rule would have done:

| Offered (per second) | p95 delay, lowest to highest test | Tests passing the original rule |
|---|---|---|
| 200 | 9.7 to 9.9 ms | 5 of 5 |
| 300 | 126.1 to 291.2 ms | 3 of 5 |
| 320 | 344.7 to 430.9 ms | 0 of 5 |
| 340 | 382.8 to 457.7 ms | 0 of 5 |
| 360 | 334.7 to 436.2 ms | 0 of 5 |
| 380 | 371.3 to 431.1 ms | 0 of 5 |

The delay was steady in all of these tests, so the right number of payments was still being sent. But anyone who
prefers the original rule would have no result at 320 or 340 at all, and only three tests at 300. For
that reason, the 340 figure should always be mentioned together with the rule change. The main result of
200 per second passes both rules.

## 6. What is not affected

- The main results at 200 per second and below. They had no failures and very little delay.
- The conclusion that Polygon Edge is the recommended network. That is based on the 200 per second
  result.

These tests used smaller machines than the main ones, so better hardware would probably not do worse. That is why
the numbers here are described as a minimum. Nobody has tested it on full-size machines, though.

## 7. Why the question about the waiting line has no answer

The original question could not be answered with this setup, even after everything above. A longer line accepts more payments. Every
accepted payment then has to be asked about, which creates more work for the overloaded computer, and that
makes the test more likely to be thrown out. The setting being tested would be changing which tests survive, so comparing the
survivors would not be fair. More repeats would not fix that.

What did show up in the usable tests is that the line changes how payments fail. With the normal line, payments were
turned away immediately. With the longer one, they were accepted and then ran out of time.
