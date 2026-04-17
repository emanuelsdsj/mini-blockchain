import hashlib
import json
from typing import List


def _sha256(data: str) -> str:
    return hashlib.sha256(data.encode()).hexdigest()


def build_merkle_tree(transactions: List[dict]) -> str:
    """
    Builds a Merkle tree from a list of transaction dicts and returns the root hash.

    Each leaf is SHA256(json(tx)). Pairs are hashed together up the tree.
    If the level has an odd count, the last node is duplicated — standard Bitcoin behavior.
    Empty transaction list returns SHA256("").
    """
    if not transactions:
        return _sha256("")

    leaves = [_sha256(json.dumps(tx, sort_keys=True)) for tx in transactions]

    # duplicate last leaf if odd — same as Bitcoin does it
    if len(leaves) % 2 == 1:
        leaves.append(leaves[-1])

    while len(leaves) > 1:
        next_level = []
        for i in range(0, len(leaves), 2):
            combined = leaves[i] + leaves[i + 1]
            next_level.append(_sha256(combined))
        if len(next_level) > 1 and len(next_level) % 2 == 1:
            next_level.append(next_level[-1])
        leaves = next_level

    return leaves[0]
