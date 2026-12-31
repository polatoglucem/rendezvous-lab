"""Deterministic weighted rendezvous placement for distributed caches."""
import hashlib
import math
from collections.abc import Mapping

def _score(key: str, node: str, weight: float) -> float:
    h = hashlib.blake2b(digest_size=8, person=b"placement-v1")
    for value in (key, node):
        data = value.encode("utf-8")
        h.update(len(data).to_bytes(8, "big"))
        h.update(data)
    # The top 52 bits and midpoint keep u strictly between zero and one.
    u = ((int.from_bytes(h.digest(), "big") >> 12) + 0.5) / (1 << 52)
    return math.log(-math.log(u)) - math.log(weight)

def owners(key: str, nodes: Mapping[str, float], replicas: int = 1) -> tuple[str, ...]:
    """Assign ordered distinct owners, with positive capacity weights."""
    if not isinstance(key, str):
        raise TypeError("key must be a string")
    if not isinstance(replicas, int) or isinstance(replicas, bool) or replicas < 1:
        raise ValueError("replicas must be a positive integer")
    if replicas > len(nodes):
        raise ValueError("not enough distinct nodes")
    for node, weight in nodes.items():
        if not isinstance(node, str) or not node:
            raise ValueError("node names must be nonempty strings")
        if not math.isfinite(weight) or weight <= 0:
            raise ValueError("weights must be finite and positive")
    return tuple(sorted(nodes, key=lambda n: (_score(key, n, nodes[n]), n))[:replicas])

def placement(keys, nodes, replicas=1):
    return {key: owners(key, nodes, replicas) for key in keys}

def churn(before, after):
    if before.keys() != after.keys():
        raise ValueError("key sets must match")
    if not before:
        return {"primary": 0.0, "replica_membership": 0.0}
    return {
        "primary": sum(before[k][0] != after[k][0] for k in before) / len(before),
        "replica_membership": sum(set(before[k]) != set(after[k]) for k in before) / len(before),
    }
