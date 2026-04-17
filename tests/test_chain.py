import pytest

from blockchain.chain import Blockchain


@pytest.fixture
def chain():
    return Blockchain(difficulty=2)


def test_genesis_block(chain):
    assert len(chain.chain) == 1
    assert chain.chain[0].index == 0
    assert chain.chain[0].previous_hash == "0" * 64


def test_mine_increases_chain_length(chain):
    chain.mine(miner_address="miner1")
    assert len(chain.chain) == 2


def test_mined_block_has_coinbase(chain):
    block = chain.mine(miner_address="miner1")
    senders = [t.sender for t in block.transactions]
    assert "network" in senders


def test_pending_transactions_cleared_after_mine(chain):
    chain.add_transaction("alice", "bob", 5.0)
    chain.mine(miner_address="miner1")
    assert len(chain.pending_transactions) == 0


def test_chain_is_valid(chain):
    chain.add_transaction("alice", "bob", 5.0)
    chain.mine(miner_address="miner1")
    assert chain.is_valid()


def test_tampered_transaction_breaks_chain(chain):
    chain.add_transaction("alice", "bob", 5.0)
    chain.mine(miner_address="miner1")
    # directly mutate a transaction without recomputing hashes
    chain.chain[1].transactions[0].amount = 99999.0
    assert not chain.is_valid()


def test_tampered_hash_link_breaks_chain(chain):
    chain.mine(miner_address="miner1")
    chain.chain[1].previous_hash = "deadbeef"
    assert not chain.is_valid()


def test_consensus_replaces_shorter_chain(chain):
    longer = Blockchain(difficulty=2)
    longer.mine("miner1")
    longer.mine("miner1")

    assert chain.replace_chain(longer.chain)
    assert len(chain.chain) == len(longer.chain)


def test_consensus_rejects_shorter_chain(chain):
    chain.mine("miner1")
    chain.mine("miner1")

    shorter = Blockchain(difficulty=2)
    assert not chain.replace_chain(shorter.chain)


def test_consensus_rejects_invalid_chain(chain):
    longer = Blockchain(difficulty=2)
    longer.mine("miner1")
    longer.mine("miner1")
    longer.chain[1].previous_hash = "tampered"

    assert not chain.replace_chain(longer.chain)
