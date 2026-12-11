# A2 negative control: what the program structure alone costs (r48 weights, unchanged)

All runs: official CLI `simulate sprint <strat> --seeds 8-39`, r48 move bound, only the node graph varies.

| variant | graph | result | finished | by-node note |
|---|---|---|---|---|
| single C2 | drive only (no recover) | **2.27** | 32/32 | — |
| C2r | drive + recover(BACK) | **2.27** | 32/32 | get_up free, falls 21 |
| C | drive→finish @t≥1.8 + recover(BACK) | **2.27** | 32/32 | finish fell 18, all recovered |
| A | launch→drive @0.3→finish @1.8 + recover(BACK) | 2.34 | **20/32** | fell in finish 20, 11 fatal |
| B | A with recover→drive | 2.34 | 20/32 | identical to A |
| **C3** | **launch→drive @0.3 only** | **2.34** | **20/32** | **fell in drive 18, 9 fatal** |

## Finding

A node→node **entry at t≥0.3** (C3) reproduces the whole 0.07 s + 12-seed damage.
A handoff at t≥1.8 with a single preceding node is free (C), and `get_up`→BACK is free (C2r).
So the cost is not "1.8 s handoff" and not the phase count: it is **re-entering the trained controller at
t≥0.3**, where its obs history/command context differs from the spawn-start trajectory.

⇒ A finish-phase move must be trained (or warm-started) to accept that entry, not merely cloned.
⇒ C3 is the cheapest pre-registered gate for any new phase move (must not fall to 20/32).
