# When is a NEAR payment "settled"?

This sounds like a small detail, but it changes how fast NEAR looks. This document explains what the study counts as settled and why.

---

## 1. The definition

**A NEAR payment is settled when NEAR marks it as `FINAL`.** After that, the whole network agrees on it and it cannot be reversed.

## 2. The faster option that was not used

NEAR also has an earlier stage called `EXECUTED_OPTIMISTIC`:

| Stage | What it means |
|---|---|
| `EXECUTED_OPTIMISTIC` | One shard (one part of the network) has carried out the payment. The rest of the network has not confirmed it, so it could still change |
| `FINAL` | The whole network has confirmed it |

Using the earlier stage would have made NEAR look faster than it is. It would also have been unfair to Polygon Edge, where a payment is really final as soon
as it is in a block. A family should not be told that their money has arrived when only one part of the network thinks so.

## 3. How the program makes sure of this

The usual Python library for NEAR (called `py-near`) has a ready-made function for looking up a payment. That function does not let you choose which stage to wait for. It gives back whatever
the computer it asks uses by default. It would have worked, and the numbers would have looked fine, but they would have measured the
wrong thing. The study's program asks NEAR directly:

```python
result = await provider.json_rpc("tx", {
    "tx_hash": tx_ref,
    "sender_account_id": signer,
    "wait_until": "FINAL",
})
```

The code is in `harness/adapters/near.py`, in the function `await_confirmation`.

## 4. The same question for all three networks

| Network | A payment is settled when | Why |
|---|---|---|
| **Polygon Edge** | It is in a block | A block is final right away, so waiting for more blocks would only add time |
| **Lightning** | The sender gets back a secret code that proves the receiver was paid | The payment cannot be undone after that |
| **NEAR** | It is marked `FINAL` | The earlier stage can still change |

These are different steps, because the networks work differently. But each of them is the first moment when the payment really cannot be reversed, and that is what makes
the comparison fair.

## 5. The 60-second limit

A payment that is not settled within 60 seconds counts as failed on all three networks. It might still go through later, but by then it has
already failed the person who is waiting for it.

The data also records how a payment failed. `timeout` means that it was sent but did not settle in time. `failed` means that it was refused. This
difference turned out to be important on Polygon Edge ([POLYGON_ANALYSIS.md](../POLYGON_ANALYSIS.md), sections 2 and 5).
