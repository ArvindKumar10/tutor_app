"""
Inefficiency : need to saperate so torch is not called again and again and 
"""

import chromadb
import torch
import math
from pathlib import Path
from chromadb.config import Settings
from src.common.config import CHROMA_DIR,CHROMA_DIR_TEST,CHUNK_DIR_TEST
from src.common.display import create_progress_v1
from src.chunking.chunks_load import load_chunks
from src.embedding.embedding_models import load_embedding_model, available_device
# from typing import Any
import pdb
"""
## Step 5 ? Initialise ChromaDB Collection
ChromaDB is configured with:
- **Cosine distance** (matches what bge-m3 is trained with)
- **Persistent storage** at vectordb/chroma_db/
- If the collection already exists, we resume from where we left off (safe to re-run)
"""


COLLECTION_NAME = "AI_Tutor"
ALL_CHUNKS = CHUNK_DIR_TEST / "all_chunks.jsonl"
BATCH_SIZE = 16 # reduce to 8 if you hit OOM on 6 GB VRAM
MAX_SEQ_LENGTH   = 512  # bge-m3 supports up to 8192, but 512 is fast and sufficient for chunks


display = create_progress_v1(
    description_format = "[bold blue]{task.description}",
    percentage_format= "[progress.percentage]{task.percentage:>3.0f}%  {task.completed}/{task.total} batches"
)
embed_model = load_embedding_model()
device = available_device()

def init_chroma_collection(
        db_location: Path = CHROMA_DIR_TEST, 
        collection_name : str = COLLECTION_NAME,
) -> chromadb.Collection:
    
    client = chromadb.PersistentClient(
        path=str(db_location),
        settings=Settings(anonymized_telemetry=False),
        )
    return client.get_or_create_collection(
        name= collection_name,
        metadata={"hnsw:space": "cosine"}, # cosine similarity
        )

collection = init_chroma_collection()
already_in_db = collection.count()
# chunks = 'X'*5000  # replace 'X'*5000  chunks count
chunks = load_chunks(ALL_CHUNKS)
to_add = max(0, len(chunks)-already_in_db)  

display.console.print(f"[bold green]? ChromaDB collection ready:[/] '{COLLECTION_NAME}'")
display.console.print(f"  Vectors already stored: {already_in_db:,}")
display.console.print(f"  Vectors to add        : {len(chunks) - already_in_db:,}")


"""
## Step 6 ? Batch Embed & Upsert into ChromaDB

**Key design decisions:**
- **Batch size 16** ? safe for 6 GB VRAM with bge-m3 at 512 tokens
- **Upsert** (not insert) ? idempotent, safe to re-run; existing chunks are updated not duplicated
- **Metadata stored per chunk** ? chapter, section, page, topic, pdf name, chunk type
- Metadata values are cast to str / int / loat only ? ChromaDB does not support lists or None
"""

def safe_meta_value(v):
    """ChromaDB metadata only supports str, int, float, bool ? coerce everything else."""
    if v is None:
        return ""
    if isinstance(v, (str, int, float, bool)):
        return v
    return str(v)


def chunk_to_metadata(chunk: dict) -> dict:
    """Build a flat metadata dict from a chunk (no lists, no None)."""
    return {
        "pdf_name":      safe_meta_value(chunk.get("pdf_name")),
        "topic":         safe_meta_value(chunk.get("topic")),
        "chapter":       safe_meta_value(chunk.get("chapter")),
        "section":       safe_meta_value(chunk.get("section")),
        "page":          safe_meta_value(chunk.get("page")),
        "heading_level": safe_meta_value(chunk.get("heading_level", 0)),
        "chunk_type":    safe_meta_value(chunk.get("chunk_type", "text")),
        "char_count":    safe_meta_value(chunk.get("char_count", 0)),
        "callout_type":  safe_meta_value(chunk.get("callout_type", "")),
        "caption":       safe_meta_value(chunk.get("caption", "")),
        "is_duplicate":  False,   # only uniques reach this file
    }

# Build set of IDs already in ChromaDB (for resume support)
# existing_ids = set()
# if already_in_db > 0:
#     display.console.print("[yellow]Fetching existing IDs for resume check...[/]")
#     # Fetch in pages of 5000
#     offset = 0
#     page   = 5000
#     while True:
#         batch = collection.get(limit=page, offset=offset, include=[])
#         if not batch["ids"]:
#             break
#         existing_ids.update(batch["ids"])
#         offset += page
#         if len(batch["ids"]) < page:
#             break
#     display.console.print(f"  Found {len(existing_ids):,} existing IDs")

def fetch_existing_ids(collection: chromadb.Collection) -> set[str]:
    existing_ids = set()
    already_in_db = collection.count()
    if already_in_db > 0:
        display.console.print("[yellow]Fetching existing IDs for resume check...[/]")
        offset = 0
        page = 5000
        while True:
            batch = collection.get(limit=page, offset = offset, include=[])
            if not batch['ids']:
                break
            existing_ids.update(batch["ids"])
            offset += page
            if len(batch["ids"]) < page:
                break
        display.console.print(f"  Found {len(existing_ids):,} existing IDs")
    return existing_ids


# def process_new_chunks(chunks = chunks, collection = collection):
existing_ids = fetch_existing_ids(collection=collection)
def process_new_chunks(chunks: list[dict]=chunks, collection: chromadb.Collection=collection) -> None:
    new_chunks = [c for c in chunks if c["chunk_id"] not in existing_ids]
    
    if not new_chunks:
        display.console.print("[green]All chunks are already embedded. Nothing to do.[/]")
        return
    
    display.console.print(f"\n[bold]Embedding {len(new_chunks):,} new chunks is batches of {BATCH_SIZE}..[/]\n")
    num_batches = math.ceil(len(new_chunks)/BATCH_SIZE)
    embedded = 0
    errors = 0

    with display as progress:
        task= progress.add_task("Embedding + upserting", total=num_batches)

        for i in range(0, len(new_chunks), BATCH_SIZE):
            batch_chunks = new_chunks[i : i + BATCH_SIZE]
            texts        = [c["text"] for c in batch_chunks]
            ids          = [c["chunk_id"] for c in batch_chunks]
            metas        = [chunk_to_metadata(c) for c in batch_chunks]
            try:
                # Embed 
                embed = embed_model.encode(
                    texts,
                    batch_size = BATCH_SIZE,
                    max_length = MAX_SEQ_LENGTH,
                    return_dense = True,
                    return_sparse = False,
                    return_colbert_vecs = False,
                )
                embeddings = [vec.tolist() for vec in embed["dense_vecs"]]

                # Upsert into ChromaDB
                collection.upsert(
                    ids = ids,
                    embeddings = embeddings,
                    documents = texts,
                    metadatas = metas,
                )
                embedded += len(batch_chunks)

            except Exception as e:
                errors += len(batch_chunks)
                progress.console.print(f"  [red]Batch {i//BATCH_SIZE+1} failed: {e}[/]")

            progress.update(task, description = f"Batch {i//BATCH_SIZE+1}/{num_batches}")
            progress.advance(task)
        
        if device == 'cuda':
            torch.cuda.empty_cache()
        
        display.console.print(f"\n[bold green]? Ingestion complete[/]")
        display.console.print(f"  Newly embedded     : {embedded:,}")
        display.console.print(f"  Errors             : {errors:,}")
        display.console.print(f"  Total in ChromaDB  : {collection.count():,}")

def chroma_db_collection_summary(collection: chromadb.Collection = collection, db_path: Path = CHROMA_DIR_TEST, collection_name:str = COLLECTION_NAME):
    if collection:
        display.console.print(f"[bold green]ChromaDB collection '{COLLECTION_NAME}'[/]")
        display.console.print(f"  Total vectors : {collection.count():,}")
        display.console.print(f"  Persist path  : {CHROMA_DIR_TEST.resolve()}")
        display.console.print(f"\n[bold]Index is ready for next phase (Retrieval & Search)[/]")





if __name__=="__main__":
    # exsisting_ids = fetch_existing_ids()
    # print(exsisting_ids)
    # process_new_chunks(chunks,collection)
    collection = init_chroma_collection()
    chroma_db_collection_summary(collection)