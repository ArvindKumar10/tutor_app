from src.common.config import BOOKS_DIR_TEST, OUTPUT_DIR_TEST, OUTPUT_DIR,CHUNK_DIR_TEST
from src.common.display import create_progress
from collections import Counter
import statistics
import json


display = create_progress()

def inspect_chunks():

    sample_jsonl = sorted(CHUNK_DIR_TEST.glob("*.jsonl"))
    sample_jsonl = [f for f in sample_jsonl if f.name == "all_chunks.jsonl"]

    if sample_jsonl:
        with open(sample_jsonl[0], encoding= "utf-8") as f:
            lines = f.readlines()

        display.console.print(f"[bold cyan]File:[/] {sample_jsonl[0].name}  ({len(lines)} chunks)\n")

        for line in lines[:3]:
            c = json.loads(line)
            display.console.print(f"[bold]chunk_id:[/] {c['chunk_id']}")
            display.console.print(f"  type      : {c.get('chunk_type','text')}")
            display.console.print(f"  chapter   : {c.get('chapter','')}")
            display.console.print(f"  section   : {c.get('section','')}")
            display.console.print(f"  page      : {c.get('page','')}")
            display.console.print(f"  chars     : {c['char_count']}")
            display.console.print(f"  duplicate : {c.get('is_duplicate', False)}")
            display.console.print(f"  text      : {c['text'][:300]}...")
            display.console.print()
    else:
        display.console.print("[red]No .jsonl files found ? check Step 6 ran successfully.[/]")        

def all_chunks_stats():

    all_chunks_path = CHUNK_DIR_TEST / "all_chunks.jsonl"
    # print(all_chunks_path)
    sizes = []
    topics = []
    types  = []

    with open(all_chunks_path, encoding="utf-8") as f:
        for line in f:
            c = json.loads(line)
            sizes.append(c["char_count"])
            topics.append(c["topic"])
            types.append(c.get("chunk_type", "text"))

    display.console.print(f"[bold]Unique chunks ready for embedding:[/] {len(sizes):,}\n")
    display.console.print("[bold]Chunk size distribution (chars):[/]")
    display.console.print(f"  Min    : {min(sizes)}")
    display.console.print(f"  Max    : {max(sizes)}")
    display.console.print(f"  Mean   : {statistics.mean(sizes):.0f}")
    display.console.print(f"  Median : {statistics.median(sizes):.0f}")   

    display.console.print("\n[bold]By topic:[/]")
    for t, n in sorted(Counter(topics).items()):
        display.console.print(f"  {t:<30} {n:>5} chunks")

    display.console.print("\n[bold]By chunk type:[/]")
    for t, n in sorted(Counter(types).items()):
        display.console.print(f"  {t:<15} {n:>5}")

if __name__ == '__main__':
    # all_chunks_stats()
    inspect_chunks()



