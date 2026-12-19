import json
import pdb
import time
from src.ingestion.pdf_discovery import discover_pdfs
from src.ingestion.pdf_parser import PDFPARSER
from src.common.display import run_with_progress, create_progress
from src.common.config import(
    BOOKS_DIR_TEST,OUTPUT_DIR_TEST
    # PARSED_DIR_TEST
)
import pdb


class ParsePipeline:
    
    def __init__(self):
        self.parser = PDFPARSER()

    def run(self):
        # pdb.set_trace()
        failed = []
        skipped = 0
        success = 0
        pdf_records = discover_pdfs(BOOKS_DIR_TEST)
        display = create_progress()
        with display as progress:
            ### undo the comment below             
            task = progress.add_task("Parsing PDFs", total=len(pdf_records))
            for pdf in pdf_records:
                pdf_path = pdf['pdf_path']
                topic = pdf['topic']
                output_file = (
                    OUTPUT_DIR_TEST / 
                    # f"{pdf['filename'].stem}.json"
                    f"{pdf['filename'].split('.')[  0]}.json"
                )
                ### undo the comment below 
                progress.update(task, description=f"[cyan]{pdf['pdf_path'].name[:55]}[/]")
                        # Skip already-parsed files (re-run safe)
                if output_file.exists():
                    # progress.console.print(f"  [yellow]SKIP[/] {pdf_path.name} (already parsed)")
                    progress.console.print(f"  [yellow]SKIP[/] {pdf['pdf_path'].name} (already parsed)")

                    skipped += 1
                    progress.advance(task)
                    continue
                try:
                    t0 = time.time()
                    parsed = self.parser.parse_pdf(
                        pdf_path,
                        topic
                )
                    # parsed = parse_pdf(pdf_path, topic)
                    elapsed = time.time() - t0
                    with open(output_file, "w", encoding="utf-8") as f:
                        json.dump(parsed, f, indent=2, ensure_ascii=False)

                    sec_count   = len(parsed["sections"])
                    table_count = len(parsed["tables"])
                    fig_count   = len(parsed["figures"])
                    url_count   = len(parsed["urls"])
                    callout_cnt = len(parsed["callouts"])
                    progress.console.print(
                        f"  [green]?[/] {pdf_path.name} | "
                        f"pages={parsed['page_count']} | sections={sec_count} | "
                        f"tables={table_count} | figs={fig_count} | "
                        f"urls={url_count} | callouts={callout_cnt} | "
                        f"{elapsed:.1f}s"
                    )
                    success += 1            
                except Exception as e:
                    failed.append({"pdf": pdf_path.name, "error": str(e)})
                    progress.console.print(f"  [red]? FAILED[/] {pdf_path.name}: {e}")
                    progress.advance(task)


            # --- Save failure log ---
            fail_log = OUTPUT_DIR_TEST / "failed_pdfs.txt"
            with open(fail_log, "w", encoding="utf-8") as f:
                for entry in failed:
                    f.write(f"{entry['pdf']}\t{entry['error']}\n")

            display.console.print(f"\n[bold green]? Parsing complete[/]")
            display.console.print(f"  Succeeded : {success}")
            display.console.print(f"  Skipped   : {skipped} (already parsed)")
            display.console.print(f"  Failed    : {len(failed)}")
            display.console.print(f"  Failure log: {fail_log}")



if __name__ == "__main__":
    ParsePipeline().run()