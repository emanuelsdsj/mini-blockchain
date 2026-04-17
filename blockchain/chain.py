from typing import List, Optional

from blockchain.block import Block, Transaction
from blockchain.merkle import build_merkle_tree
from blockchain.pow import DEFAULT_DIFFICULTY, is_valid_proof, mine_block


class Blockchain:
    def __init__(self, difficulty: int = DEFAULT_DIFFICULTY):
        self.chain: List[Block] = []
        self.pending_transactions: List[Transaction] = []
        self.difficulty = difficulty
        self._create_genesis()

    def _create_genesis(self) -> None:
        genesis = Block(
            index=0,
            transactions=[],
            previous_hash="0" * 64,
            timestamp=0.0,
        )
        genesis.merkle_root = build_merkle_tree([])
        genesis = mine_block(genesis, self.difficulty)
        self.chain.append(genesis)

    @property
    def last_block(self) -> Block:
        return self.chain[-1]

    def add_transaction(self, sender: str, recipient: str, amount: float) -> int:
        """Queue a transaction. Returns the index of the block that will include it."""
        self.pending_transactions.append(Transaction(sender, recipient, amount))
        return self.last_block.index + 1

    def mine(self, miner_address: str) -> Block:
        """Mine a new block with all pending transactions plus coinbase reward."""
        self.pending_transactions.append(
            Transaction(sender="network", recipient=miner_address, amount=1.0)
        )

        block = Block(
            index=len(self.chain),
            transactions=self.pending_transactions[:],
            previous_hash=self.last_block.hash,
        )
        block.merkle_root = build_merkle_tree([t.to_dict() for t in block.transactions])
        block = mine_block(block, self.difficulty)

        self.pending_transactions = []
        self.chain.append(block)
        return block

    def is_valid(self, chain: Optional[List[Block]] = None) -> bool:
        """
        Walk the chain and verify:
        1. Each block's previous_hash matches the actual hash of the prior block.
        2. Each block's proof of work is valid.
        """
        chain = chain or self.chain
        for i in range(1, len(chain)):
            current = chain[i]
            previous = chain[i - 1]

            if current.previous_hash != previous.hash:
                return False
            if not is_valid_proof(current, self.difficulty):
                return False
            # recompute merkle root to catch tampered transactions
            expected_root = build_merkle_tree([t.to_dict() for t in current.transactions])
            if current.merkle_root != expected_root:
                return False

        return True

    def replace_chain(self, candidate: List[Block]) -> bool:
        """
        Nakamoto consensus: the longest valid chain wins.
        Returns True if we replaced our chain.
        """
        if len(candidate) <= len(self.chain):
            return False
        if not self.is_valid(candidate):
            return False
        self.chain = candidate
        return True

    def to_dict(self) -> dict:
        return {"chain": [b.to_dict() for b in self.chain], "length": len(self.chain)}
