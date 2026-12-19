from docling.document_converter import DocumentConverter
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.document_converter import PdfFormatOption
from src.common.display import create_progress

# Build a reusable Docling converter (created once, used for all PDFs)
pipeline_options = PdfPipelineOptions()
pipeline_options.do_ocr = False              # Set True only if PDFs are scanned images
pipeline_options.do_table_structure = True  # Extract table content properly


display = create_progress()
class DoclingService:

    def __init__(self):
        self.converter = DocumentConverter(
            format_options={
                InputFormat.PDF: PdfFormatOption(pipeline_options = pipeline_options)
            }
        
        # display.console.print("[bold green]? Docling converter initialised[/]")
        )
        self.print = display.console.print("[bold green]Docling converter initialised[/]")

    def parse_pdf(self, pdf_path):
        return self.converter.convert(str(pdf_path))

    