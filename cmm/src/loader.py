import json
from pydantic import TypeAdapter
from .models import Prompt, FunctionDefinition


def load_json(path: str) -> list[dict]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_prompts(path: str) -> list[Prompt]:
    return TypeAdapter(list[Prompt]).validate_python(
        load_json(path)
    )


def load_functions(path: str) -> list[FunctionDefinition]:
    return TypeAdapter(list[FunctionDefinition]).validate_python(
        load_json(path)
    )