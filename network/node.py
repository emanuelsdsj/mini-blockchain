from typing import List, Set

import requests

from blockchain.block import Block, Transaction
from blockchain.chain import Blockchain


class Node:
    def __init__(self, blockchain: Blockchain):
        self.blockchain = blockchain
        self.peers: Set[str] = set()

    def register_peer(self, address: str) -> None:
        self.peers.add(address.rstrip("/"))

    def resolve_conflicts(self) -> bool:
        """
        Ask every registered peer for their chain.
        Adopt the longest valid one we find.
        Returns True if our chain was replaced.
        """
        replaced = False
        for peer in self.peers:
            try:
                resp = requests.get(f"{peer}/chain", timeout=5)
                if resp.status_code != 200:
                    continue
                data = resp.json()
                candidate = _deserialize_chain(data["chain"])
                if self.blockchain.replace_chain(candidate):
                    replaced = True
            except requests.RequestException:
                continue
        return replaced


def _deserialize_chain(raw: list) -> List[Block]:
    blocks = []
    for b in raw:
        txs = [Transaction(**t) for t in b["transactions"]]
        block = Block(
            index=b["index"],
            transactions=txs,
            previous_hash=b["previous_hash"],
            timestamp=b["timestamp"],
            nonce=b["nonce"],
            merkle_root=b["merkle_root"],
            hash=b["hash"],
        )
        blocks.append(block)
    return blocks
