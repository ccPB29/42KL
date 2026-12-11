import json
from .models import FunctionDefinition
from llm_sdk import Small_LLM_Model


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


def generate(model: Small_LLM_Model, text: str) -> str:
    """Generate tokens autoregressively."""
    ids = model.encode(text)[0].tolist()
    generated: list[int] = []

    for _ in range(20):
        logits = model.get_logits_from_input_ids(ids)
        next_id = max(range(len(logits)), key=lambda i: logits[i])

        ids.append(next_id)
        generated.append(next_id)

    return model.decode(generated)


