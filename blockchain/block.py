import hashlib
import json
from dataclasses import dataclass, field
from time import time
from typing import List


@dataclass
class Transaction:
    sender: str
    recipient: str
    amount: float

    def to_dict(self) -> dict:
        return {"sender": self.sender, "recipient": self.recipient, "amount": self.amount}


@dataclass
class Block:
    index: int
    transactions: List[Transaction]
    previous_hash: str
    timestamp: float = field(default_factory=time)
    nonce: int = 0
    merkle_root: str = ""
    hash: str = ""

    def header_dict(self) -> dict:
        # hash is derived from this — doesn't include itself
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "merkle_root": self.merkle_root,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce,
        }

    def compute_hash(self) -> str:
        raw = json.dumps(self.header_dict(), sort_keys=True)
        return hashlib.sha256(raw.encode()).hexdigest()

    def to_dict(self) -> dict:
        return {
            **self.header_dict(),
            "transactions": [t.to_dict() for t in self.transactions],
            "hash": self.hash,
        }
