from pathlib import Path
from src.common.display import run_with_progress, display_summary_table, create_progress
import pdb

display = create_progress()

def discover_pdfs(root_path: Path):
    """discover files from a give folder"""
    pdf_records = []
    stopper = 0
    # pdb.set_trace()
    for pdf_path in sorted(root_path.rglob("*.pdf")):
        if ".ipynb_checkpoints" in pdf_path.parts:
            continue
        topic = pdf_path.parent.name if pdf_path.parent != root_path else "General"
        pdf_records.append({
            "pdf_path": pdf_path,
            "filename": pdf_path.name,
            "topic": topic
        }) 
    display.console.print(f"\n[bold cyan]Found {len(pdf_records)} PDFs[/]\n")
    display_summary_table(pdf_records,"PDF Parsing Summary",  "topic", "filename")
    return pdf_records

