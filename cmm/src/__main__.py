import argparse
import json
from pydantic import ValidationError
from .loader import load_prompts, load_functions
from llm_sdk import Small_LLM_Model
from .engine import build_prompt, generate
from .decoder import load_token_bytes
from pathlib import Path



def main() -> None:
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--functions_definition",
        default="data/input/functions_definition.json"
    )
    parser.add_argument(
        "--input",
        default="data/input/function_calling_tests.json"
    )
    parser.add_argument(
        "--output",
        default="data/output/function_calling_results.json"
    )

    args = parser.parse_args()

    try:
        functions = load_functions(args.functions_definition)
        prompts = load_prompts(args.input)
    except OSError as e:
        print(f"File error: {e}")
        return
    except json.JSONDecodeError as e:
        print(f"Invalid JSON: {e}")
        return
    except ValidationError as e:
        print(f"Invalid data: {e}")
        return

    try:
        model = Small_LLM_Model()
    except Exception as e:
        print(f"Model loading failed: {e}")
        return

    # result = generate(model, text)
    # print(result)

    token_bytes = load_token_bytes(model)

    results = []
    for i in prompts:
        text = build_prompt(i.prompt, functions)
        result = generate(model, text, token_bytes, functions)
        print(result)

        obj = json.loads(result)
        obj["prompt"] = i.prompt
        results.append(obj)

    Path(args.output).parent.mkdir(parents=True, exist_ok=True)

    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    main()