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

BOOKS_DIR_TEST = Path("/notebooks/test/")
BOOKS_DIR_TEST.mkdir(parents=True,exist_ok=True)
PARSED_DIR_TEST = Path("/notebooks/test/data/parsed")
PARSED_DIR_TEST.mkdir(parents=True,exist_ok=True)

OUTPUT_DIR_TEST = Path("/notebooks/test/parsed_output")
OUTPUT_DIR_TEST.mkdir(parents=True, exist_ok=True)

CHUNK_DIR_TEST = Path("notebooks/test/chunks_output")
CHUNK_DIR_TEST.mkdir(parents=True, exist_ok=True)


# Chunking parameters
MIN_CHUNK_CHARS    = 150   # discard chunks shorter than this (usually headings alone)
MAX_CHUNK_CHARS    = 1800  # soft ceiling ? split if a paragraph exceeds this
OVERLAP_SENTENCES  = 1     # sentences to repeat at start of next chunk for context

# Deduplication parameters
MINHASH_NUM_PERM   = 128   # higher = more accurate, slower
DEDUP_THRESHOLD    = 0.85  # Jaccard similarity threshold to call two chunks duplicates
# ??????????????????????????????????????????????????????????????????????????

display = create_progress()
def test():
    display.console.print(f"[bold green]Books directory:[/]  {BOOKS_DIR_TEST.resolve()}")
    display.console.print(f"[bold green]Output directory:[/]  {OUTPUT_DIR_TEST.resolve()}")
    display.console.print(f"[bold green]Books directory:[/]  {BOOKS_DIR_TEST.exists()}")
    display.console.print(f"[bold green]Books directory:[/]  {CHUNK_DIR_TEST.exists()}")