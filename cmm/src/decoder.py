import json
from llm_sdk import Small_LLM_Model


def load_token_bytes(model: Small_LLM_Model) -> dict[int, bytes]:
    """Load and convert vocabulary into raw bytes."""
    path = model.get_path_to_vocab_file()

    with open(path, "r", encoding="utf-8") as f:
        vocab = json.load(f)

    visible = (
        list(range(33, 127))
        + list(range(161, 173))
        + list(range(174, 256))
    )

    mapping = {chr(b): b for b in visible}

    n = 256
    for b in range(256):
        if b not in visible:
            mapping[chr(n)] = b
            n += 1

    return {
        token_id: bytes(mapping[c] for c in token)
        for token, token_id in vocab.items()
    }


