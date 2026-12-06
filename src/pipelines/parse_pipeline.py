import json
import pdb
from src.ingestion.pdf_discovery import discover_pdfs
from src.ingestion.pdf_parser import PDFPARSER
from src.common.config import(
    BOOKS_DIR_TEST,
    PARSED_DIR_TEST
)



class ParsePipeline:
    
    def __init__(self):
        self.parser = PDFPARSER()

    def run(self):
        
        pdfs = discover_pdfs(BOOKS_DIR_TEST)
        
        for pdf in pdfs:
            result = self.parser.parse_pdf(
                pdf['pdf_path'],
                pdf['topic']
            )
            # pdb.set_trace()
            output_file = (
                PARSED_DIR_TEST / 
                # f"{pdf['filename'].stem}.json"
                f"{pdf['filename'].split('.')[  0]}.json"
            )
            print("output_file:",output_file)
            with open(output_file,'w') as f:
                json.dump(
                    result,
                    f,
                    indent=2,
                    ensure_ascii=True
                )



