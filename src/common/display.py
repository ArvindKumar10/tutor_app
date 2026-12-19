from pathlib import Path
from typing import Iterable, Callable, Any, Dict, List
from rich.console import Console
from rich.progress import (
    Progress,
    SpinnerColumn,
    TextColumn,
    BarColumn,
    TimeElapsedColumn,
)

from rich.table import Table

console = Console()

def create_progress() -> Progress:
    """Returns a standardized Rich Progress bar for PDF parsing tasks."""
    return Progress(
        SpinnerColumn(),
        TextColumn("[bold blue]{task.description}"),
        BarColumn(),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        TimeElapsedColumn(),
        console=console,
    )

def create_progress_v1(
    description_format: str = "[bold blue]{task.description}",
    percentage_format: str = "[progress.percentage]{task.percentage:>3.0f}%",
) -> Progress:
    """Returns a standardized Rich Progress bar with customizable text columns."""
    return Progress(
        SpinnerColumn(),
        TextColumn(description_format),
        BarColumn(),
        TextColumn(percentage_format),
        TimeElapsedColumn(),
        console=console,
    )

# remove the below comment once implemented
# with create_progress(
#     description_format="[progress.description]{task.description}",
#     percentage_format=(
#         "[progress.percentage]{task.percentage:>3.0f}% "
#         " {task.completed}/{task.total} batches"
#     ),
# ) as progress:
#     # Your code here

def run_with_progress(
    items: Iterable[Path],
    process_fn: Callable[[Path], Any],
    description: str = "Processing PDFs...",
) -> List[Dict[str, Any]]:
    """Wraps any single-file parsing function with a live Rich progress bar."""
    item_list = list(items)
    results = []

    with create_progress() as progress:
        task_id = progress.add_task(description, total=len(item_list))
        for item in item_list:
            progress.update(task_id, description=f"Parsing [cyan]{item.name}[/cyan]")
            try:
                output = process_fn(item)
                results.append({"file": item.name, "status": "Success", "output": output})
            except Exception as exc:
                results.append({"file": item.name, "status": f"Error: {exc}", "output": None})
            progress.advance(task_id)

    return results

def display_summary_table(results: List[Dict[str, Any]], title: str = "PDF Parsing Summary", col_name1: str = "status", col_name2: str = "filename" ) -> None:
    """Renders a clean Rich summary table in both Jupyter notebooks and terminals."""
    table = Table(title=title, show_header=True, header_style="bold magenta")
    table.add_column(col_name2, style="cyan")
    table.add_column(col_name1, style="green")

    for row in results:
        status = row[col_name1]
        style = "green" if status == "Success" else "bold red"
        table.add_row(row[col_name2], f"[{style}]{status}[/{style}]")

    console.print(table)



# from src.ingestion.pdf_discovery import discover_pdfs
# from src.ingestion.docling_service import parse_single_pdf
# from src.common.display import run_with_progress, display_summary_table

# def run():
#     pdfs = discover_pdfs("data/raw")
#     results = run_with_progress(pdfs, parse_single_pdf, description="Docling Ingestion")
#     display_summary_table(results)

if __name__ == "__main__":
    display_summary_table([{"status":"ok","filename":"1"},{"status":"green","filename":"3"},{"status":"blue","filename":"7"}]    )
