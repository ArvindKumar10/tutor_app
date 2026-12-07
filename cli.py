import argparse

from src.pipelines.parse_pipeline import ParsePipeline
from src.inspect_.inspect_output  import inspect_json
from src.pipelines.inspect_pipeline import *
from src.pipelines.chunking_pipeline import chunk_pipeline
# from src.pipeline import *

def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "command",
        choices=[
            "parse",
            "inspect",
            "chunk",
        ]
    )

    args = parser.parse_args()

    if args.command == "parse":
        ParsePipeline().run()
    elif args.command == "inspect":
        inspect_json()
    elif args.command == "chunk":
        chunk_pipeline()




if __name__ == "__main__":
    main()