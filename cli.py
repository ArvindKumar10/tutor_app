import argparse

from src.pipelines.parse_pipeline import ParsePipeline
from src.inspection.inspect_output  import inspect_json
from src.pipelines.inspect_pipeline import *
from src.pipelines.chunking_pipeline import chunk_pipeline
from src.manifest.corpus_manifest import build_corpus_manifest
from src.pipelines.embed_pipeline import process_new_chunks,chroma_db_collection_summary
# from src.pipeline import *
# import pdb

def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "command",
        choices=[
            "parse",
            "inspect",
            "manifest",
            "chunk",
            "embed",
        ]
    )

    args = parser.parse_args()
    if args.command == "parse":
        ParsePipeline().run()
    elif args.command == "inspect":
        inspect_json()
    elif args.command == "manifest":
        build_corpus_manifest()
    elif args.command == "chunk":
        chunk_pipeline()
    elif args.command == "embed":
        process_new_chunks()
        chroma_db_collection_summary()





if __name__ == "__main__":
    main()