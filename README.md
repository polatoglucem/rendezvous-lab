# rendezvous-lab

A tiny, dependency-free weighted rendezvous hashing implementation. It assigns cache keys to ranked replica owners without a ring or a shared placement table.

The hash of a key and node maps to a uniform number in (0,1). Ranking nodes by an exponential race with their capacity as its rate gives larger nodes proportionally more keys. Every node has an independent score, so adding/removing a node doesn't reshuffle unrelated primary owners.

```python
from rendezvous import owners
owners("object/42", {"small": 1, "large": 3, "backup": 1}, replicas=2)
```

Run on Python 3.10+:

```sh
python -m unittest -v
python demo.py
```

The demo uses 20,000 synthetic cache keys and four nodes with weights 1:2:1:1. Adding a fifth node of weight 1 moves about one-sixth of primary keys, compared with about four-fifths for simple modulo hashing. See results.txt for the exact run. The tests check determinism, proportional allocation, replica uniqueness, membership changes, validation and weight changes.

Limitations: this is a placement algorithm, not a distributed cache. No network, data movement, failure detector or load feedback. Ranking takes O(n log n) per key. The modulo baseline is deliberately unweighted; it illustrates churn, not weighted load balance.
