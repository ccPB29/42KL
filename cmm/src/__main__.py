import argparse
from .loader import load_json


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

    functions = load_json(args.functions_definition)
    prompts = load_json(args.input)

    print(functions)
    print(prompts)


if __name__ == "__main__":
    main()