import sys
import uuid

from flask import Flask, jsonify, request

from blockchain.chain import Blockchain
from network.node import Node

app = Flask(__name__)

node_id = str(uuid.uuid4()).replace("-", "")
blockchain = Blockchain()
node = Node(blockchain)


@app.route("/chain", methods=["GET"])
def get_chain():
    return jsonify(blockchain.to_dict()), 200


@app.route("/transactions/new", methods=["POST"])
def new_transaction():
    data = request.get_json() or {}
    for field in ("sender", "recipient", "amount"):
        if field not in data:
            return jsonify({"error": f"missing field: {field}"}), 400

    index = blockchain.add_transaction(data["sender"], data["recipient"], float(data["amount"]))
    return jsonify({"message": f"transaction queued for block {index}"}), 201


@app.route("/mine", methods=["GET"])
def mine():
    block = blockchain.mine(miner_address=node_id)
    return jsonify({
        "message": "block mined",
        "index": block.index,
        "hash": block.hash,
        "nonce": block.nonce,
        "transactions": [t.to_dict() for t in block.transactions],
    }), 200


@app.route("/nodes/register", methods=["POST"])
def register_nodes():
    data = request.get_json() or {}
    peers = data.get("nodes", [])
    if not peers:
        return jsonify({"error": "provide a list of node URLs in 'nodes'"}), 400

    for peer in peers:
        node.register_peer(peer)

    return jsonify({"message": "nodes registered", "peers": list(node.peers)}), 201


@app.route("/nodes/resolve", methods=["GET"])
def resolve():
    replaced = node.resolve_conflicts()
    result = {"chain": blockchain.to_dict()}
    result["message"] = "chain replaced" if replaced else "chain is already the longest"
    return jsonify(result), 200


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
    app.run(host="0.0.0.0", port=port, debug=False)
