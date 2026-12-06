from src.common.display import create_progress
from src.common.config import OUTPUT_DIR_TEST,OUTPUT_DIR
# from src.parsing.parse_catalogue import build_parse_catalogue
import json


display = create_progress()

# class inspect_json:

#     def __init__(self):
#         self.inspector = 
#         pass
def inspect_json():
    json_files = sorted(OUTPUT_DIR_TEST.glob("*.json"))
    display.console.print(f"[bold]Total parsed JSON files:[/] {len(json_files)}\n")

    if json_files:
        sample_file = json_files[0]
        display.console.print(f"[bold cyan]Inspecting:[/] {sample_file.name}\n")

        with open(sample_file, encoding="utf-8") as f:
            sample = json.load(f)

            display.console.print(f"  PDF name   : {sample['pdf_name']}")
            display.console.print(f"  Topic      : {sample['topic']}")
            display.console.print(f"  Pages      : {sample['page_count']}")
            display.console.print(f"  Sections   : {len(sample['sections'])}")
            display.console.print(f"  Tables     : {len(sample['tables'])}")
            display.console.print(f"  Figures    : {len(sample['figures'])}")
            display.console.print(f"  Callouts   : {len(sample['callouts'])}")
            display.console.print(f"  URLs       : {len(sample['urls'])}")

            # Show first section
            if sample["sections"]:
                s = sample["sections"][0]
                display.console.print(f"\n[bold]First section:[/]")
                display.console.print(f"  Chapter : {s.get('chapter', '')}")
                display.console.print(f"  Section : {s.get('section', '')}")
                display.console.print(f"  Page    : {s.get('page', '')}")
                display.console.print(f"  Text preview: {s['text'][:300]}...")

                # Show first callout if any
                if sample["callouts"]:
                    c = sample["callouts"][0]
                    display.console.print(f"\n[bold]First callout:[/] [{c['type']}] {c['text'][:200]}")

                # Show first URL if any
                if sample["urls"]:
                    display.console.print(f"\n[bold]First URL:[/] {sample['urls'][0]}")
            else:
                display.console.print("[red]No JSON files found ? check that Books/ folder is populated and Step 6 ran successfully.[/]")


if __name__ =="__main__":
    inspect_json()
    # build_parse_catalogue()


