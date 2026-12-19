from pathlib import Path
from src.common.display import run_with_progress, display_summary_table, create_progress

ROOT_DIR = Path.cwd()

## Root folder that contains your sub folder of PDFs
# BOOKS_DIR = ROOT_DIR / "data" / "books"
PARSED_DIR = ROOT_DIR / "data" / "parsed"

BOOKS_DIR = Path("/notebooks/Project-AI Tutor/Books")
BOOKS_DIR = Path("/notebooks/Drive/Books")

BOOKS_DIR.mkdir(parents=True,exist_ok=True)
PARSED_DIR.mkdir(parents=True,exist_ok=True)

OUTPUT_DIR = Path("/notebooks/Project-AI Tutor/parsed_output")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

CHROMA_DIR = Path("/vector_db/chroma_db")

BOOKS_DIR_TEST = Path("/notebooks/test/")
BOOKS_DIR_TEST.mkdir(parents=True,exist_ok=True)

PARSED_DIR_TEST = Path("/notebooks/test/data/parsed")
PARSED_DIR_TEST.mkdir(parents=True,exist_ok=True)

OUTPUT_DIR_TEST = Path("/notebooks/test/parsed_output")
OUTPUT_DIR_TEST.mkdir(parents=True, exist_ok=True)

CHUNK_DIR_TEST = Path("/notebooks/test/chunks_output")
CHUNK_DIR_TEST.mkdir(parents=True, exist_ok=True)

CHROMA_DIR_TEST = Path("/notebooks/test/vector_db")
CHROMA_DIR_TEST.mkdir(parents=True, exist_ok=True)


# Chunking parameters
MIN_CHUNK_CHARS    = 150   # discard chunks shorter than this (usually headings alone)
MAX_CHUNK_CHARS    = 1800  # soft ceiling ? split if a paragraph exceeds this
OVERLAP_SENTENCES  = 1     # sentences to repeat at start of next chunk for context

# Deduplication parameters
MINHASH_NUM_PERM   = 128   # higher = more accurate, slower
DEDUP_THRESHOLD    = 0.85  # Jaccard similarity threshold to call two chunks duplicates
# ??????????????????????????????????????????????????????????????????????????

# Embedding parameters
# bge-m3 settings
EMBED_MODEL_LOCATION = "/models/bge-m3"#"BAAI/bge-m3"
BATCH_SIZE       = 16   # reduce to 8 if you hit OOM on 6 GB VRAM
MAX_SEQ_LENGTH   = 512  # bge-m3 supports up to 8192, but 512 is fast and sufficient for chunks
CPU = False
DO_OCR = False
TABLE_STRUCTURE = True
# ChromaDB will persist here ? mapped to vec_db Podman volume
CHROMA_DIR      = Path("/vectordb/chroma_db")
CHROMA_DIR_TEST = Path("/notebooks/test/vector_db")
COLLECTION_NAME = "ai_tutor_chunks"


display = create_progress()
def test():
    display.console.print(f"[bold green]Books directory:[/]  {BOOKS_DIR_TEST.resolve()}")
    display.console.print(f"[bold green]Output directory:[/] {OUTPUT_DIR_TEST.resolve()}")
    display.console.print(f"[bold green]Books directory:[/]  {CHROMA_DIR_TEST.resolve()}")
    display.console.print(f"[bold green]Books directory:[/]  {BOOKS_DIR_TEST.exists()}")
    display.console.print(f"[bold green]Books directory:[/]  {CHUNK_DIR_TEST.exists()}")
    display.console.print(f"[bold green]Books directory:[/]  {CHROMA_DIR_TEST.exists()}")

if __name__=="__main__":
    test()