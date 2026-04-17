from blockchain.merkle import build_merkle_tree


def test_empty_returns_hash():
    root = build_merkle_tree([])
    assert isinstance(root, str) and len(root) == 64


def test_single_tx():
    tx = {"sender": "a", "recipient": "b", "amount": 1.0}
    root = build_merkle_tree([tx])
    assert len(root) == 64


def test_deterministic():
    txs = [
        {"sender": "a", "recipient": "b", "amount": 1.0},
        {"sender": "b", "recipient": "c", "amount": 2.0},
    ]
    assert build_merkle_tree(txs) == build_merkle_tree(txs)


def test_different_txs_different_root():
    txs1 = [{"sender": "a", "recipient": "b", "amount": 1.0}]
    txs2 = [{"sender": "a", "recipient": "b", "amount": 9.0}]
    assert build_merkle_tree(txs1) != build_merkle_tree(txs2)


def test_order_matters():
    tx1 = {"sender": "a", "recipient": "b", "amount": 1.0}
    tx2 = {"sender": "b", "recipient": "c", "amount": 2.0}
    assert build_merkle_tree([tx1, tx2]) != build_merkle_tree([tx2, tx1])
