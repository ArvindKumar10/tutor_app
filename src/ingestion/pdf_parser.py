from pathlib import Path
from src.common.display import run_with_progress, display_summary_table
from datetime import datetime
from src.ingestion.docling_service import DoclingService
from src.ingestion.extractors import (
    extract_urls,
    extract_callouts,
    extract_figure_captions,
    extract_table_captions,
)

class PDFPARSER:

    def __init__(self):
        # self.docling = DoclingService()
        self.converter = DoclingService()

    # def parse(self, pdf_path, topic):
    #     pass

    def parse_pdf(self, pdf_path: Path, topic: str) -> str:

            """
            Parse a single PDF with Docling.
            Returns a structured dict with:
            - metadata (filename, topic, page count)
            - sections: list of {heading, level, page, text}
            - tables: list of {caption, page, markdown}
            - figures: list of {caption, page}
            - callouts: list of {type, text}
            - urls: list of strings
            """
            result = {
                "pdf_name":    pdf_path.name,
                "topic":       topic,
                "parsed_at":   datetime.utcnow().isoformat(),
                "page_count":  None,
                "sections":    [],
                "tables":      [],
                "figures":     [],
                "callouts":    [],
                "urls":        [],
                "raw_pages":   [],   # full text per page for chunking in Notebook 2
            }


            # conv_result =  self.converter.convert(str(pdf_path))
            conv_result =  self.converter.parse_pdf(str(pdf_path))
            doc = conv_result.document
            # page count
            result['page_count'] = len(doc.pages) if doc.pages else None

            # --- collect per-page raw text (needed for semantic chunking later) ---
            page_texts = {} # page_no -> accumulated text
            for page_no,page in doc.pages.items():
                page_texts[int(page_no)] = ""


            # -- iterate document elements --
            current_chapter = ""
            current_section = ""
            current_heading_level = 0
            current_text_block = []
            current_page = 1

            all_text_parts = [] #accumulate all text for URL /callout extraction

            for element, _level in doc.iterate_items():
                elem_type  = type(element).__name__

                # --page tracking
                try:
                    page_no = int(element.prov[0].page_no) if element.prov else current_page
                except (IndexError, AttributeError):
                    page_no = current_page
                current_page = page_no     

                # -- Headings -- 
                if elem_type == "SectionHeaderItem":
                    # Save previous block before moving to new section
                    if current_text_block:
                        block_text = "\n".join(current_text_block).strip()
                        if block_text:
                            result["sections"].append({
                                "chapter": current_chapter,
                                "section": current_section,
                                "heading_level": current_heading_level,
                                "page":    current_page,
                                "text":    block_text,
                            })
                            all_text_parts.append(block_text)
                        current_text_block = []
                    
                    heading_text = element.text.strip() if hasattr(element, "text") else ""
                    level = getattr(element, "level", 1)

                    if level <= 1:
                        current_chapter = heading_text
                        current_section = ""
                    else:
                        current_section = heading_text
                    current_heading_level = level

                # -- Regular text --
                elif elem_type == "TextItem":
                    text = element.text.strip() if hasattr(element, "text") else ""
                    if text:
                        current_text_block.append(text)
                        # Page raw text
                        if page_no in page_texts:
                            page_texts[page_no] += " " + text
                # -- Tables --
                elif elem_type == "TableItem":
                    try:
                        md_table = element.export_to_markdown()
                    except Exception:
                        md_table = "[table export failed]"
                    caption = ""
                    try:
                        if element.captions:
                            caption = element.captions[0].text.strip()
                    except Exception:
                        pass
                    result["tables"].append({
                        "caption":  caption,
                        "page":     page_no,
                        "chapter":  current_chapter,
                        "section":  current_section,
                        "markdown": md_table,
                    })

                # -- Figures --
                elif elem_type == "FigureItem":
                    caption = ""
                    try:
                        if element.captions:
                            caption = element.captions[0].text.strip()
                    except Exception:
                        pass
                    if caption:  # only store figures that have captions (per design)
                        result["figures"].append({
                            "caption": caption,
                            "page":    page_no,
                            "chapter": current_chapter,
                            "section": current_section,
                        })

            # Save last text block
            if current_text_block:
                block_text = "\n".join(current_text_block).strip()
                if block_text:
                    result["sections"].append({
                        "chapter": current_chapter,
                        "section": current_section,
                        "heading_level": current_heading_level,
                        "page":    current_page,
                        "text":    block_text,
                    })
                    all_text_parts.append(block_text)

            # --- Full-document pass for URLs and callouts ---
            full_text = "\n".join(all_text_parts)
            result["callouts"] = extract_callouts(full_text)
            result["urls"]     = extract_urls(full_text)

            # --- Raw pages for chunking ---
            result["raw_pages"] = [
                {"page": p, "text": t.strip()}
                for p, t in sorted(page_texts.items())
                if t.strip()
            ]

            return result

# if __name__ =="__main__":
#     serv = DoclingService()
#     serv.converter.convert("/notebooks/Drive/Books/AgenticAI/2025_Context_Engineering_for_Multi-Agent_Systems.pdf")