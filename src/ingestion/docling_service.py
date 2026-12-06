from docling.document_converter import DocumentConverter

class DoclingService:

    def __init__(self):
        self.converter = DocumentConverter()

    def parse_pdf(self, pdf_path):
        return self.converter.convert(str(pdf_path))