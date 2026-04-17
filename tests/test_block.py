from blockchain.block import Block, Transaction


def test_hash_changes_with_nonce():
    block = Block(index=1, transactions=[], previous_hash="abc", timestamp=0.0)
    h1 = block.compute_hash()
    block.nonce = 99
    h2 = block.compute_hash()
    assert h1 != h2


def test_hash_deterministic():
    block = Block(index=1, transactions=[], previous_hash="abc", timestamp=1.0, nonce=5)
    assert block.compute_hash() == block.compute_hash()


def test_transaction_serialization():
    tx = Transaction(sender="alice", recipient="bob", amount=3.5)
    d = tx.to_dict()
    assert d == {"sender": "alice", "recipient": "bob", "amount": 3.5}


def test_block_to_dict_has_expected_keys():
    block = Block(index=0, transactions=[], previous_hash="0" * 64, timestamp=0.0)
    d = block.to_dict()
    for key in ("index", "timestamp", "merkle_root", "previous_hash", "nonce", "hash", "transactions"):
        assert key in d
