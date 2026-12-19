import time
import torch
from FlagEmbedding import BGEM3FlagModel
from src.common.config import (EMBED_MODEL_LOCATION,CHROMA_DIR_TEST,
                               BATCH_SIZE, MAX_SEQ_LENGTH,CHUNK_DIR_TEST,
                            CPU,COLLECTION_NAME,CHROMA_DIR_TEST,COLLECTION_NAME)       
from src.common.display import create_progress_v1
from src.embedding.embedding_models import load_embedding_model
from src.embedding.chroma_db import (
    init_chroma_collection, safe_meta_value,
    chunk_to_metadata, fetch_existing_ids, process_new_chunks,chroma_db_collection_summary
)
from src.chunking.chunks_load import load_chunks

# bge-m3 settings
EMBED_MODEL_LOCATION = "/models/bge-m3"
BATCH_SIZE       = 16   # reduce to 8 if you hit OOM on 6 GB VRAM
MAX_SEQ_LENGTH   = 512  # bge-m3 supports up to 8192, but 512 is fast and sufficient for chunks
CPU = False
COLLECTION_NAME = "AI_Tutor"
ALL_CHUNKS = CHUNK_DIR_TEST / "all_chunks.jsonl"



display = create_progress_v1(
    description_format = "[bold blue]{task.description}",
percentage_format= "[progress.percentage]{task.percentage:>3.0f}%  {task.completed}/{task.total} batches"
    )

model = load_embedding_model()
collection = init_chroma_collection(db_location = CHROMA_DIR_TEST,collection_name=COLLECTION_NAME)
already_in_db = collection.count()
chunks = load_chunks(ALL_CHUNKS)
to_add = max(0, len(chunks)-already_in_db)  
existing_ids = fetch_existing_ids(collection=collection)
display.console.print(f"[bold green]? ChromaDB collection ready:[/] '{COLLECTION_NAME}'")
display.console.print(f"  Vectors already stored: {already_in_db:,}")
display.console.print(f"  Vectors to add        : {len(chunks) - already_in_db:,}")
process_new_chunks(chunks=chunks,collection=collection)
chroma_db_collection_summary(collection=collection,db_path=CHROMA_DIR_TEST,collection_name=COLLECTION_NAME)


if __name__ == "__main__":
    process_new_chunks()
