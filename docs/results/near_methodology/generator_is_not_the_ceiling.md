# Is NEAR's limit really NEAR's?

When a network stops keeping up, there are always two possible reasons. The network may have reached its limit, or the program
measuring it may have. Both look exactly the same in the results. This document explains what this study tested to tell them apart
for NEAR, and which part is still not known.

**The short version:** NEAR's result of 150 payments per second is safe. The collapse at 200 and 300 per second is real data, but it is still
an open question how much of it comes from NEAR and how much comes from the measuring program.

> **A correction from 23 August 2026.** The first version of this document (12 August) claimed that the test below proved the limit was
> NEAR's own. It does not prove that. The file name is from that version and was kept so that links still work.

---

## 1. Why this was a real worry

The measuring program does two jobs. It **sends** payments at the right moment, and it **watches** each one until it settles. If it cannot
keep up, it sends payments late, and then the network is not being tested with the load that was planned.

At 200 payments per second on NEAR, the program started to fall further and further behind. One of the five tests got so far behind that
it had to be thrown out. That is what you would expect to see if the program had reached its limit.

## 2. The test

The program was tested against a stand-in that does nothing except wait. There is no blockchain involved, so any limit that shows up has to belong to
the program.

It is important how long the stand-in waits, since that decides how many payments are open at once. The first attempt used 11 seconds,
which is how long NEAR takes when it is not busy. At 200 per second NEAR took more like 50 seconds, so the test was repeated with that.

## 3. The result

| Offered (per second) | Achieved, 11 s wait | Typical worst delay (p95) | Achieved, 50 s wait | Typical worst delay (p95) |
|---|---|---|---|---|
| 10 | 9.3 | 1.8 ms | 9.3 | 2.0 ms |
| 50 | 49.1 | 1.8 ms | 49.1 | 1.9 ms |
| 100 | 99.3 | 1.6 ms | 99.3 | 1.8 ms |
| 150 | 148.8 | 1.2 ms | 148.8 | 1.6 ms |
| 200 | 199.4 | 1.2 ms | 199.4 | 1.4 ms |
| 300 | 298.6 | 1.1 ms | 298.6 | 1.2 ms |

Even with about 15,000 payments open at once, the program was only about a thousandth of a second late.

## 4. What this proves, and what it leaves out

It proves that the program can **send** 300 payments per second. It says nothing about **watching** them. The stand-in never answers
a question over the network. It just waits. With the real NEAR, the program asks about every open payment five times per
second, and each of those is a real message over the internet. With 15,000 open payments, that is about 75,000 questions every second.

On Polygon Edge this problem is much smaller, because the program looks at each new block and only then looks up the payments inside it, once each. On NEAR
it keeps asking about every open payment until that payment is done.

| Claim | Status |
|---|---|
| The program can send 300 payments per second | Shown by this test |
| NEAR can handle 150 payments per second | Shown by the main results, which passed the delay rule |
| The collapse at 200 and 300 per second is NEAR's own | **Still open** |

## 5. Two possible explanations for the delay

1. **NEAR was slowing down.** Payments took around 50 seconds and not 12, so more of them were open at the same time.
2. **The program was overloaded by its own questions.** More open payments mean more questions, and those compete with the
   sending.

Both could be true at once, since the first one causes the second one.

**What later tests showed.** NEAR was tested again on 23 August. Every one of the tests at 200 per second was thrown out, and it was
always because the program had fallen behind (0.32 to 0.74 seconds). Not one was thrown out because of NEAR. This makes the second explanation more
likely than it looked at first, but it does not settle the question.

## 6. What was done with the test that was too late

It was left out, as the rule says. The delay grew by 39.6, 41.1, **54.3**, 38.6 and 29.7 milliseconds in the five tests, and the rule allows
50. Four tests remain at that load. It would have been easy to argue that the third one should stay in, but making exceptions after seeing the
results is exactly what the rules are supposed to prevent.

## 7. How to describe this in the paper

NEAR's sustainable throughput was measured at 150 payments per second. The measuring program was separately shown to be able to send 300 per second. On
NEAR, it has to check every open payment by itself, so its own work grows when payments pile up. For that reason, the drop at 200 and 300
per second cannot be blamed on NEAR alone.

## 8. How to run this test

```bash
.venv/bin/python -m harness.cli --db /tmp/capacity50.sqlite capacity --window 60 --settle-delay 50
```

The number after `--settle-delay` should be how long the network takes at the load you want to check. These tests are labeled `capacity-check` and
are always left out of the results.

A better version of this test would use a stand-in that answers questions over a real network connection. Nobody has built one yet, and it
is what the study would need to close this question.
