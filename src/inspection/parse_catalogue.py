from src.common.display import create_progress
from src.common.config import OUTPUT_DIR_TEST,OUTPUT_DIR
import json
from collections import Counter
import pdb # remove this code
def build_parse_catalogue():
    catalogue=[]
    display = create_progress()
    for jf in sorted(OUTPUT_DIR_TEST.glob("*.json")):
        print("jf:",jf) # remove this line
        if jf.name in ("parse_catalogue.json",):
            continue
        with open(jf, encoding="utf-8") as f:
            d = json.load(f)
        catalogue.append({
            "json_file":    jf.name,
            "pdf_name":     d["pdf_name"],
            "topic":        d["topic"],
            "page_count":   d["page_count"],
            "section_count":len(d["sections"]),
            "table_count":  len(d["tables"]),
            "figure_count": len(d["figures"]),
            "callout_count":len(d["callouts"]),
            "url_count":    len(d["urls"]),
            "parsed_at":    d["parsed_at"],
        })   

    cat_path = OUTPUT_DIR_TEST / "parse_catalogue.json"
    with open(cat_path, "w", encoding="utf-8") as f:
        json.dump(catalogue, f, indent=2, ensure_ascii=False)

    display.console.print(f"[bold green]? Catalogue saved:[/] {cat_path}")
    display.console.print(f"  Total PDFs catalogued: {len(catalogue)}")

    # Topic breakdown
    
    topic_counts = Counter(c["topic"] for c in catalogue)
    display.console.print("\n[bold]PDFs by topic:[/]")
    for topic, count in sorted(topic_counts.items()):
        display.console.print(f"  {topic:<30} {count} PDFs")

def build_corpus_manifest():
    """
    updated version of build_parse_catalogue() added topic search 
    """
    manifest = []
    display = create_progress()
    manifest_filename = "corpus_manifest.json"

    for jf in sorted(OUTPUT_DIR_TEST.glob("*.json")):
        print("jf:",jf) # remove this line
        if jf.name == manifest_filename:
            continue
        with open(jf, encoding="utf-8") as f:
            d = json.load(f)
        manifest.append({
            "json_file":     jf.name,
            "pdf_name":      d["pdf_name"],
            "topic":         d["topic"],
            "page_count":    d["page_count"],
            "section_count": len(d["sections"]),
            "table_count":   len(d["tables"]),
            "figure_count":  len(d["figures"]),
            "callout_count": len(d["callouts"]),
            "url_count":     len(d["urls"]),
            "parsed_at":     d["parsed_at"],
        })

    # Unindented: Write and print once after scanning all JSONs
    manifest_path = OUTPUT_DIR_TEST / manifest_filename
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)

    display.console.print(f"[bold green]✓ Manifest saved:[/] {manifest_path}")
    display.console.print(f"  Total PDFs indexed: {len(manifest)}")

    topic_counts = Counter(c["topic"] for c in manifest)
    display.console.print("\n[bold]PDFs by topic:[/]")
    for topic, count in sorted(topic_counts.items()):
        display.console.print(f"  {topic:<30} {count} PDFs")






if __name__ =="__main__":
    # build_parse_catalogue()
    build_corpus_manifest()