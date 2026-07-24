import hashlib, time

chain = []

def add_block(data):
    index = len(chain) + 1
    timestamp = time.time()
    prev_hash = chain[-1]["hash"] if chain else "0"

    block = {
        "index": index,
        "timestamp": timestamp,
        "data": data,
        "prev_hash": prev_hash
    }

    # Calculate SHA-256 hash of block header & payload
    block_contents = f"{index}{timestamp}{data}{prev_hash}"
    block["hash"] = hashlib.sha256(block_contents.encode()).hexdigest()
    chain.append(block)
    return block

def get_chain():
    return chain

def verify_chain():
    for i in range(len(chain)):
        block = chain[i]
        prev_hash = chain[i - 1]["hash"] if i > 0 else "0"
        if block["prev_hash"] != prev_hash:
            return False
        recalculated = hashlib.sha256(
            f"{block['index']}{block['timestamp']}{block['data']}{block['prev_hash']}".encode()
        ).hexdigest()
        if block["hash"] != recalculated:
            return False
    return True