import re
from src.common.display import create_progress

"""
Helper functions to extract special content 
Docling gives us structured text. These helpers pull out:
- Special callouts: TIP, NOTE, WARNING, BEST PRACTICE, PITFALL
- URLs: embedded in the text
- Figure captions: (lines starting with 'Figure N:')
"""

CALLOUT_PATTERN = re.compile(
    r'\s*(TIP|NOTE|WARNING|CAUTION|BEST PRACTICE|PITFALL|TRICK|IMPORTANT|HINT|ALERT|DIVE DEEPER)\s*[:\-]?\s*(.+)',
    re.IGNORECASE | re.MULTILINE
)

URL_PATTERN = re.compile(r'https?://[^\s<>"'']+')

FIGURE_PATTERN = re.compile(r'^\s*Figure\s+\d+[:\.]\s*(.+)', re.IGNORECASE | re.MULTILINE)

TABLE_CAPTION_PATTERN = re.compile(r'^\s*Table\s+\d+[:\.]\s*(.+)', re.IGNORECASE | re.MULTILINE)


def extract_callouts(text: str) -> list[dict]:
    """Extract TIP / NOTE / WARNING style blocks from text."""
    results = []
    for match in CALLOUT_PATTERN.finditer(text):
        results.append({
            "type": match.group(1).upper(),
            "text": match.group(2).strip()
        })
    return results

def extract_urls(text: str) -> list[str]:
    """Extract all HTTP/HTTPS URLs from text."""
    return list(set(URL_PATTERN.findall(text)))

def extract_figure_captions(text: str) -> list[str]:
    """Extract figure captions, e.g. 'Figure 3: Transformer Architecture'."""
    return [m.group(0).strip() for m in FIGURE_PATTERN.finditer(text)]

def extract_table_captions(text: str) -> list[str]:
    """Extract table captions."""
    return [m.group(0).strip() for m in TABLE_CAPTION_PATTERN.finditer(text)]

# display = create_progress()
# display.console.print("[bold green]? Helper functions defined[/]")

