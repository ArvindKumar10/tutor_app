from src.common.display import create_progress
from src.common.config import OUTPUT_DIR_TEST, OUTPUT_DIR, CHUNK_DIR_TEST
from src.chunking.hashing import build_lsh, text_to_minhash
from src.chunking.chunker import build_callout_chunk, build_chunks_from_section, build_table_chunk, split_into_sentences
import json

catalogue_path = OUTPUT_DIR_TEST / "corpus_manifest.json"
display = create_progress()

def chunk_pipeline():
    
    with open(catalogue_path, encoding= "utf-8") as f:
        catalogue = json.load(f)
    display.console.print(f"[bold]Processing {len(catalogue)} PDFs...\n[/]")

    lsh = build_lsh()           # corpus-wide dedup index
    lsh_key_to_chunk_id = {}    # maps LSH key -> first seen chunk_id

    total_chunks       = 0
    total_duplicates   = 0
    total_tables       = 0
    total_callouts     = 0
    all_chunks_path    = CHUNK_DIR_TEST / "all_chunks.jsonl"
    all_chunks_file    = open(all_chunks_path, "w", encoding="utf-8")

    with display as progress:
        task = progress.add_task("Chunking", total=len(catalogue))

    for entry in catalogue:
        json_path = OUTPUT_DIR_TEST / entry["json_file"]
        progress.update(task, description=f"[cyan]{entry['pdf_name'][:55]}[/]")

        with open(json_path, encoding="utf-8") as f:
            parsed = json.load(f)
 
        pdf_name = parsed["pdf_name"]
        topic    = parsed["topic"]
        out_path = CHUNK_DIR_TEST / (json_path.stem + ".jsonl")
        counter  = [0]  # mutable int passed by reference

        pdf_chunks = []
        # -- Text section chunks --
        for section in parsed.get("sections", []):
            for chunk in build_chunks_from_section(section, pdf_name, topic, counter):
                chunk.setdefault("chunk_type", "text")
                pdf_chunks.append(chunk)

        # -- Table chunks --
        for table in parsed.get("tables", []):
            tc = build_table_chunk(table, pdf_name, topic, counter)
            if tc:
                pdf_chunks.append(tc)
                total_tables += 1

        # -- Callout chunks --
        for callout in parsed.get("callouts", []):
            cc = build_callout_chunk(callout, pdf_name, topic, counter)
            pdf_chunks.append(cc)
            total_callouts += 1

        # -- Deduplication pass --
        with open(out_path, "w", encoding="utf-8") as pdf_out:
            for chunk in pdf_chunks:
                text = chunk["text"]
                if len(text.split()) < 6:
                    continue   # too short to shingle

                mh = text_to_minhash(text)
                try:
                    result = lsh.query(mh)
                except Exception:
                    result = []

                if result:
                    # Duplicate found
                    chunk["is_duplicate"] = True
                    chunk["duplicate_of"] = lsh_key_to_chunk_id.get(result[0], result[0])
                    total_duplicates += 1
                else:
                    chunk["is_duplicate"] = False
                    lsh_key = chunk["chunk_id"]
                    lsh.insert(lsh_key, mh)
                    lsh_key_to_chunk_id[lsh_key] = chunk["chunk_id"]
                    # Only non-duplicates go to all_chunks
                    all_chunks_file.write(json.dumps(chunk, ensure_ascii=False) + "\n")

                # All chunks (inc duplicates) written per-PDF file for audit
                pdf_out.write(json.dumps(chunk, ensure_ascii=False) + "\n")
                total_chunks += 1

        progress.advance(task)

    all_chunks_file.close()

    display.console.print(f"\n[bold green]? Chunking complete[/]")
    display.console.print(f"  Total chunks produced   : {total_chunks:,}")
    display.console.print(f"  Duplicate chunks skipped: {total_duplicates:,}  ({100*total_duplicates/max(total_chunks,1):.1f}%)")
    display.console.print(f"  Table chunks            : {total_tables:,}")
    display.console.print(f"  Callout chunks          : {total_callouts:,}")
    display.console.print(f"  Unique chunks (for embed): {total_chunks - total_duplicates:,}")
    display.console.print(f"  Combined file           : {all_chunks_path}")


if __name__ == "__main__":
    chunk_pipeline()