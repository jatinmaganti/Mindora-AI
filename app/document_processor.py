
import os
import pandas as pd
import pymupdf

from typing import List, Optional
from docx import Document
from pptx import Presentation


class DocumentProcessor:

    def __init__(self):

        self.supported_formats = {
            '.txt': self._extract_txt,
            '.md': self._extract_txt,
            '.csv': self._extract_csv,
            '.pdf': self._extract_pdf,
            '.docx': self._extract_docx,
            '.pptx': self._extract_pptx,
            '.xlsx': self._extract_xlsx
        }

    # Main extraction function
    def extract_text(self, file_path: str) -> Optional[str]:

        try:
            _, ext = os.path.splitext(file_path.lower())

            if ext not in self.supported_formats:
                raise ValueError(f"Unsupported file format: {ext}")

            print(f"Extracting text from: {file_path}")

            text = self.supported_formats[ext](file_path)

            if not text or not text.strip():
                print("No readable text found in the file.")
                return None

            return text.strip()

        except Exception as e:
            print(f"Error extracting text: {str(e)}")
            return None

    # TXT and Markdown extraction
    def _extract_txt(self, file_path: str) -> str:

        with open(file_path, 'r', encoding='utf-8-sig') as file:
            return file.read()

    # CSV extraction
    def _extract_csv(self, file_path: str) -> str:

        df = pd.read_csv(file_path)

        return df.to_string(index=False)

    # PDF extraction using PyMuPDF
    def _extract_pdf(self, file_path: str) -> str:

        text = ""

        with pymupdf.open(file_path) as pdf:

            for page_number, page in enumerate(pdf, start=1):

                page_text = page.get_text("text")

                if page_text:
                    text += f"\n--- Page {page_number} ---\n"
                    text += page_text + "\n"

        return text.strip()

    # DOCX extraction including tables
    def _extract_docx(self, file_path: str) -> str:

        doc = Document(file_path)

        text_parts = []

        # Extract paragraphs
        for paragraph in doc.paragraphs:

            if paragraph.text.strip():
                text_parts.append(paragraph.text)

        # Extract tables
        for table in doc.tables:

            for row in table.rows:

                row_text = " | ".join(
                    cell.text.strip() for cell in row.cells
                )

                if row_text.strip():
                    text_parts.append(row_text)

        return "\n".join(text_parts)

    # PPTX extraction
    def _extract_pptx(self, file_path: str) -> str:

        presentation = Presentation(file_path)

        text_parts = []

        for slide_number, slide in enumerate(
            presentation.slides, start=1
        ):

            text_parts.append(f"\n--- Slide {slide_number} ---")

            for shape in slide.shapes:

                # Extract text
                if shape.has_text_frame:

                    if shape.text.strip():
                        text_parts.append(shape.text)

                # Extract tables
                if shape.has_table:

                    for row in shape.table.rows:

                        row_text = " | ".join(
                            cell.text.strip() for cell in row.cells
                        )

                        if row_text.strip():
                            text_parts.append(row_text)

        return "\n".join(text_parts)

    # Excel extraction
    def _extract_xlsx(self, file_path: str) -> str:

        excel_data = pd.read_excel(
            file_path,
            sheet_name=None,
            engine='openpyxl'
        )

        text_parts = []

        for sheet_name, df in excel_data.items():

            text_parts.append(f"\n--- Sheet: {sheet_name} ---")

            if not df.empty:
                text_parts.append(
                    df.to_string(index=False)
                )

        return "\n".join(text_parts)

    # Text chunking for RAG
    def chunk_text(
        self,
        text: str,
        chunk_size: int = 1000,
        overlap: int = 200
    ) -> List[str]:

        if not text:
            return []

        if chunk_size <= 0:
            raise ValueError("chunk_size must be greater than zero")

        if overlap < 0 or overlap >= chunk_size:
            raise ValueError(
                "overlap must be non-negative and smaller than chunk_size"
            )

        if len(text) <= chunk_size:
            return [text]

        chunks = []

        start = 0

        while start < len(text):

            end = start + chunk_size

            chunk = text[start:end]

            if chunk.strip():
                chunks.append(chunk)

            start += chunk_size - overlap

        return chunks

    # File validation
    def validate_file(self, file_path: str) -> bool:

        if not os.path.exists(file_path):
            return False

        _, ext = os.path.splitext(file_path.lower())

        return ext in self.supported_formats
