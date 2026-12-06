import argparse

from src.pipelines.parse_pipeline import ParsePipeline
# from src.pipeline import *

def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "command",
        choices=[
            "parse"
        ]
    )

    args = parser.parse_args()

    if args.command == "parse":
        ParsePipeline().run()


if __name__ == "__main__":
    main()