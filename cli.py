import argparse

from src.pipelines.parse_pipeline import ParsePipeline
from src.parsing.inspect_output  import inspect_json
# from src.pipeline import *

def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "command",
        choices=[
            "parse",
            "inspect",
        ]
    )

    args = parser.parse_args()

    if args.command == "parse":
        ParsePipeline().run()
    elif args.command == "inspect":
        inspect_json()




if __name__ == "__main__":
    main()