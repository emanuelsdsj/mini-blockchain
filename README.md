# mini-blockchain

A functional blockchain built from scratch in Python. No crypto libraries, no shortcuts — just the raw mechanics that make a blockchain actually work.

Covers the parts I always wanted to understand from the inside: how Merkle trees protect transaction integrity, why PoW is annoying to compute but trivial to verify, and how Nakamoto consensus resolves conflicts without any coordination. Plus a small REST API so you can run multiple nodes and watch them sync.

## What's inside

```
blockchain/
  block.py      — Block and Transaction dataclasses, hash computation
  merkle.py     — Merkle tree builder (SHA256, Bitcoin-style leaf duplication)
  pow.py        — Proof of Work: brute-force nonce search + verification
  chain.py      — Blockchain: mine, validate, consensus (longest chain)
network/
  node.py       — Peer registry + chain sync via HTTP
api/
  app.py        — Flask REST API
tests/          — 19 unit tests
```

## How it works

### Blocks

Each block contains a list of transactions, the hash of the previous block, a nonce, and a Merkle root. The block's own hash is computed from a canonical header dict — timestamp, index, previous_hash, merkle_root, nonce. Crucially, the hash field is not part of the input to avoid circular dependency.

```
Block N-1                Block N
┌──────────────┐         ┌──────────────┐
│ ...          │         │ prev_hash ───┼──▶ hash(Block N-1)
│ hash ────────┼────────▶│ merkle_root  │
└──────────────┘         │ nonce        │
                         │ timestamp    │
                         └──────────────┘
```

### Merkle Tree

Transaction integrity is protected by a Merkle tree. The root hash goes into the block header, so changing a single transaction amount changes the root, which changes the block hash, which breaks the chain.

```
        root
       /    \
    h(AB)  h(CD)
    /  \   /  \
  h(A) h(B) h(C) h(D)   ← leaf = SHA256(json(tx))
```

If the count is odd, the last leaf is duplicated — same convention Bitcoin uses.

### Proof of Work

Mining just increments a nonce until the block hash starts with `0000` (difficulty 4). Finding it costs real CPU time; verifying it is a single hash call. That asymmetry is the whole security model.

```python
while not block.hash.startswith("0000"):
    block.nonce += 1
    block.hash = block.compute_hash()
```

### Consensus

No voting, no coordination. Just: whoever has the longest valid chain wins. When a node calls `/nodes/resolve`, it fetches chains from all registered peers and replaces its own if it finds a longer valid one.

This is exactly Nakamoto consensus — simple enough to fit in one method, yet it's what secures billions of dollars in real networks.

## Running it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

Start two nodes:

```bash
python api/app.py 5000
python api/app.py 5001
```

Register peers and mine some blocks:

```bash
# register nodes with each other
curl -X POST http://localhost:5000/nodes/register \
  -H "Content-Type: application/json" \
  -d '{"nodes": ["http://localhost:5001"]}'

# add a transaction and mine on node 5000
curl -X POST http://localhost:5000/transactions/new \
  -H "Content-Type: application/json" \
  -d '{"sender": "alice", "recipient": "bob", "amount": 10}'

curl http://localhost:5000/mine
curl http://localhost:5000/mine

# resolve consensus on node 5001 — it will adopt 5000's longer chain
curl http://localhost:5001/nodes/resolve
```

### API endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/chain` | Full chain as JSON |
| POST | `/transactions/new` | Queue a transaction |
| GET | `/mine` | Mine a block with pending transactions |
| POST | `/nodes/register` | Register peer node URLs |
| GET | `/nodes/resolve` | Run consensus against all peers |

## Tests

```bash
pytest tests/ -v
```

19 tests covering block hashing, Merkle tree properties, mining, chain validation, tamper detection, and consensus.

## What's not here

Difficulty adjustment, P2P networking (uses HTTP polling instead of push), UTXO model, signatures, mempool prioritization. This is a learning tool, not a production chain. The goal was to understand the core mechanics without the noise.
