# The first test after a restart fails a little more often

While the NEAR tests were running, there was a small pattern in the failures. The first test after the network had been restarted seemed to fail more
payments than the others. This document explains what was seen and why nothing was changed because of it. It is a side note, and none of the
main results depend on it.

---

## 1. What was seen

These are the failure rates of the first four groups of tests, in the order they were run:

| Group | 1st | 2nd | 3rd | 4th | 5th | What came before it |
|---|---|---|---|---|---|---|
| $10 at 10 per second | **0.95%** | 0.73% | 0.66% | 0.44% | 0.54% | The start of testing |
| $10 at 25 per second | 0.19% | 0.51% | **2.11%** | 0.40% | 1.55% | Other tests |
| $10 at 50 per second | 0.15% | 0.08% | **0.45%** | 0.10% | 0.20% | Other tests |
| $200 at 10 per second | **2.93%** | 1.68% | 1.50% | 0.41% | 0.69% | A break of 248 minutes |

In the two groups that came right after a restart, the first test was the worst one. In the two groups that followed other tests, it was not.

The long break happened because two validators had been removed from the network for about 4 hours (this is explained in
[adversarial_arm.md](adversarial_arm.md), section 3). Testing started again about one minute after they were back.

## 2. How much it matters

| Group | Average with the first test | Average without it | Difference |
|---|---|---|---|
| $10 at 10 per second | 0.664% | 0.593% | 0.07 points |
| $200 at 10 per second | 1.442% | 1.070% | 0.37 points |

A network is only called unsustainable when 5% or more of its payments fail, so this is far too small to change any conclusion.

## 3. What these failures are

In the worst test, all of the failures had the same message, which says that the payment does not exist. This means that NEAR never accepted the payment
in the first place. Nothing was taken from the sender, and a real system would just try again.

## 4. Why nothing was changed

Two fixes were considered:

- **Waiting a few minutes after each restart.** The tests that were already done had not waited, so the later ones would not have been comparable with
  them.
- **Leaving these tests out.** None of the rules allow that. Making up a new rule after seeing which tests it would remove is exactly what
  the locked rules are there to prevent.

So the tests were kept. They make the range of the results a little wider, which is a fair picture of what happened.

## 5. It might be real

A network that has just let two validators back in is not in perfect shape, because its computers still have to reconnect with
each other. A payment network also has to work in the minutes after a problem, so this is worth knowing about. It is not only a
mistake in the testing.

## 6. Why it should not be used as a finding

- There were only two restarts, and nobody planned them as a test.
- The results vary more than this without any restart. In the second group, they went from 0.19% to 2.11%.
- Other things were different too, such as the time of day and how long the network had been running.
- Nobody measured what was going on inside the network at that point.

## 7. How to find these tests in the data

Each test has a start time (`t0_wall`) and an end time (`ended_wall`). Normally there are about 6 minutes between the starts of two tests. A much
longer break means that there was a restart, and the test right after it is the one to look at.
