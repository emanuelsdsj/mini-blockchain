from blockchain.block import Block

DEFAULT_DIFFICULTY = 4


def mine_block(block: Block, difficulty: int = DEFAULT_DIFFICULTY) -> Block:
    """
    Increments nonce until block hash starts with `difficulty` leading zeros.

    This is intentionally CPU-bound and slow. That's the security model —
    finding a valid nonce costs real compute, but verifying it is instant.
    With difficulty=4 you're looking for a hash like 0000f3a9...
    """
    target = "0" * difficulty
    block.nonce = 0
    block.hash = block.compute_hash()

    while not block.hash.startswith(target):
        block.nonce += 1
        block.hash = block.compute_hash()

    return block


def is_valid_proof(block: Block, difficulty: int = DEFAULT_DIFFICULTY) -> bool:
    """Check that the stored hash is correct and meets difficulty."""
    return (
        block.hash.startswith("0" * difficulty)
        and block.hash == block.compute_hash()
    )
