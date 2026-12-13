import json
from .models import FunctionDefinition
from llm_sdk import Small_LLM_Model
from .decoder import mask_logits, is_number_with_suffix_prefix, is_string_with_suffix_prefix, is_valid_string
from typing import Callable
from time import perf_counter


def build_prompt(
    prompt: str,
    functions: list[FunctionDefinition]
) -> str:
    """Build the input prompt for the LLM."""
    definitions = [f.model_dump() for f in functions]

    return (
        "Select the correct function and extract its arguments.\n"
        "Return a JSON object with name and parameters.\n"
        f"Available functions: {json.dumps(definitions)}\n"
        f"User request: {prompt}\n"
        "Response:"
    )


def generate(
    model: Small_LLM_Model,
    text: str,
    token_bytes: dict[int, bytes],
    functions: list[FunctionDefinition]
) -> str:
    """Generate tokens with prefix constraints."""
    ids = model.encode(text)[0].tolist()

    current = b""
    targets = [
        b'{"name":' + json.dumps(f.name).encode("utf-8")
        for f in functions
    ]

    current = generate_segment(
    model,
    ids,
    token_bytes,
    lambda raw: any(
        target.startswith(raw) for target in targets
    ),
    lambda raw: raw in targets
)

    selected_name = json.loads(
        current.decode("utf-8") + "}"
    )["name"]

    selected_function = next(
        f for f in functions if f.name == selected_name
    )

    parameters = list(selected_function.parameters.items())

    if parameters:
        target = (
            b',"parameters":{'
            + json.dumps(parameters[0][0]).encode("utf-8")
            + b":"
        )

        current += generate_segment(
            model,
            ids,
            token_bytes,
            lambda raw: target.startswith(raw),
            lambda raw: raw == target
        )

        for i, (name, definition) in enumerate(parameters):
            if i + 1 < len(parameters):
                next_name = parameters[i + 1][0]
                suffix = (
                    b","
                    + json.dumps(next_name).encode("utf-8")
                    + b":"
                )
            else:
                suffix = b"}}"

            if definition.type == "number":
                current += generate_segment(
                    model,
                    ids,
                    token_bytes,
                    lambda raw: is_number_with_suffix_prefix(raw, suffix),
                    lambda raw: raw.endswith(suffix)
                )

            elif definition.type == "boolean":
                targets = [
                    b"true" + suffix,
                    b"false" + suffix
                ]

                current += generate_segment(
                    model,
                    ids,
                    token_bytes,
                    lambda raw: any(
                        target.startswith(raw) for target in targets
                    ),
                    lambda raw: raw in targets
                )

            elif definition.type == "string":
                current += generate_segment(
                    model, ids, token_bytes,
                    lambda raw: is_string_with_suffix_prefix(raw, suffix),
                    lambda raw: (
                        raw.endswith(suffix)
                        and is_valid_string(raw[:-len(suffix)])
                    )
                )

            else:
                raise ValueError(f"Unsupported type: {definition.type}")
            
    else:
        target = b',"parameters":{}}'

        current += generate_segment(
            model,
            ids,
            token_bytes,
            lambda raw: target.startswith(raw),
            lambda raw: raw == target
        )

    return current.decode("utf-8")


# def generate_segment(
#     model: Small_LLM_Model,
#     ids: list[int],
#     token_bytes: dict[int, bytes],
#     is_valid: Callable[[bytes], bool],
#     is_complete: Callable[[bytes], bool],
#     max_tokens: int = 128
# ) -> bytes:
#     """Generate a constrained segment."""
#     current = b""

#     for _ in range(max_tokens):
#         logits = model.get_logits_from_input_ids(ids)

#         # top = sorted(
#         #     range(len(logits)),
#         #     key=lambda i: logits[i],
#         #     reverse=True
#         # )[:5]

#         # for i in top:
#         #     print(token_bytes.get(i), logits[i])

#         mask_logits(logits, current, token_bytes, is_valid)

#         next_id = max(range(len(logits)), key=lambda i: logits[i])

#         if logits[next_id] == float("-inf"):
#             raise ValueError("No valid tokens available")

#         ids.append(next_id)
#         current += token_bytes[next_id]

#         # print(current, flush=True)

#         if is_complete(current):
#             return current

#     raise ValueError("Generation limit exceeded")


def generate_segment(
    model: Small_LLM_Model,
    ids: list[int],
    token_bytes: dict[int, bytes],
    is_valid: Callable[[bytes], bool],
    is_complete: Callable[[bytes], bool],
    max_tokens: int = 128
) -> bytes:
    """Generate a constrained segment."""
    current = b""

    for _ in range(max_tokens):
        t0 = perf_counter()

        logits = model.get_logits_from_input_ids(ids)
        t1 = perf_counter()

        mask_logits(logits, current, token_bytes, is_valid)
        t2 = perf_counter()

        next_id = max(range(len(logits)), key=lambda i: logits[i])
        t3 = perf_counter()

        print(
            f"Model: {t1-t0:.3f}s | "
            f"Mask: {t2-t1:.3f}s | "
            f"Select: {t3-t2:.3f}s",
            flush=True
        )

        if logits[next_id] == float("-inf"):
            raise ValueError("No valid tokens available")

        ids.append(next_id)
        current += token_bytes[next_id]

        if is_complete(current):
            return current

    raise ValueError("Generation limit exceeded")