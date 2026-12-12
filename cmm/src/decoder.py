import json
from llm_sdk import Small_LLM_Model
import re
from collections.abc import Callable
import codecs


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


def mask_logits(
    logits: list[float],
    current: bytes,
    token_bytes: dict[int, bytes],
    is_valid: Callable[[bytes], bool]
) -> None:
    """Mask invalid tokens."""
    for i in range(len(logits)):
        raw = token_bytes.get(i)

        if not raw or not is_valid(current + raw):
            logits[i] = float("-inf")


def is_valid_number(raw: bytes) -> bool:
    """Check whether bytes represent a valid JSON number."""
    pattern = rb"-?(0|[1-9][0-9]*)(\.[0-9]+)?([eE][+-]?[0-9]+)?"
    return re.fullmatch(pattern, raw) is not None


def is_number_prefix(raw: bytes) -> bool:
    """Check whether bytes can form a valid number."""
    return (
        is_valid_number(raw)
        or is_valid_number(raw + b"0")
    )


def is_number_with_suffix_prefix(
    raw: bytes,
    suffix: bytes
) -> bool:
    """Check a number followed by a fixed suffix."""
    if is_number_prefix(raw):
        return True

    for i in range(1, len(raw)):
        if (
            is_valid_number(raw[:i])
            and suffix.startswith(raw[i:])
        ):
            return True

    return False


def is_valid_string(raw: bytes) -> bool:
    """Check whether bytes represent a valid JSON string."""
    raw = raw.lstrip(b" \t\r\n")
    if not raw.startswith(b'"') or not raw.endswith(b'"'):
        return False

    try:
        return isinstance(json.loads(raw.decode("utf-8")), str)
    except (UnicodeDecodeError, json.JSONDecodeError):
        return False


def is_string_prefix(raw: bytes) -> bool:
    """Check whether bytes can form a valid JSON string."""
    raw = raw.lstrip(b" \t\r\n")
    if not raw or is_valid_string(raw):
        return True

    try:
        codecs.utf_8_decode(raw, "strict", False)
    except UnicodeDecodeError:
        return False

    pattern = (
        rb'"([^"\\\x00-\x1f]|\\(["\\/bfnrt]|u[0-9a-fA-F]{4}))*'
        rb'(\\(u[0-9a-fA-F]{0,3})?)?'
    )

    return re.fullmatch(pattern, raw) is not None


def is_string_with_suffix_prefix(raw: bytes, suffix: bytes) -> bool:
    """Check a JSON string followed by a fixed suffix."""
    if is_string_prefix(raw):
        return True

    for i in range(1, len(raw)):
        if (
            is_valid_string(raw[:i])
            and suffix.startswith(raw[i:])
        ):
            return True

    return False

