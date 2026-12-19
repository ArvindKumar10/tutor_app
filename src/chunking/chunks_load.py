"""
Create a separate separate file chunking processing and uploading to db , so multiple dbs (Lance DB) could be utilized

"""


from src.common.config import CHUNK_DIR_TEST
from src.common.display import create_progress
from pathlib import Path
import json
from typing import Any

ALL_CHUNKS = CHUNK_DIR_TEST / "all_chunks.jsonl"
display = create_progress()
display.console.print(f"[bold]ALL Chunks {ALL_CHUNKS}")
def chunks_loader_legecy(all_chunks: Path ) -> None:
    chunks = []
    with open(all_chunks, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                chunks.append(json.loads(line))
    display.console.print(f"[bold]Loaded {len(chunks):,} unique chunks[/]")

    if chunks:
        #preview first chunk
        c = chunks[0]
        display.console.print(f"\n[bold cyan]Sample chunk:[/]")
        display.console.print(f"  chunk_id : {c['chunk_id']}")
        display.console.print(f"  pdf_name : {c['pdf_name']}")
        display.console.print(f"  topic    : {c['topic']}")
        display.console.print(f"  chapter  : {c.get('chapter','')}")
        display.console.print(f"  page     : {c.get('page','')}")
        display.console.print(f"  chars    : {c['char_count']}")
        display.console.print(f"  text     : {c['text'][:200]}...")        

def load_chunks(all_chunks_path: Path = ALL_CHUNKS) -> list[dict[str, Any]]:
    """Read a JSONL file and  returns a list of parsed chunk dictionaries"""
    with open(all_chunks_path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]

def preview_chunk(chunks: list[dict[str, Any]], index: int = 0) -> None:
    """Prints a summary count and inspects a single sample chunk."""
    display = create_progress()
    display.console.print(f"[bold]ALL Chunks:[/] {ALL_CHUNKS}")
    display.console.print(f"[bold]Loaded {len(chunks):,} unique chunks[/]")

    if not chunks:
        display.console.print("[yellow]No chunks found to preview.[/]")
        return

    # Safely fall back to index 0 if requested index is out of range
    c = chunks[index] if index < len(chunks) else chunks[0]

    display.console.print("\n[bold cyan]Sample chunk:[/]")
    display.console.print(f"  chunk_id : {c['chunk_id']}")
    display.console.print(f"  pdf_name : {c['pdf_name']}")
    display.console.print(f"  topic    : {c['topic']}")
    display.console.print(f"  chapter  : {c.get('chapter', '')}")
    display.console.print(f"  page     : {c.get('page', '')}")
    display.console.print(f"  chars    : {c['char_count']}")
    display.console.print(f"  text     : {c['text'][:200]}...")



if __name__ == "__main__":
    chunks = load_chunks(ALL_CHUNKS)
    preview_chunk(chunks)
