"""
Resume text extraction service.
Extracts text from PDF and DOCX files.
"""

import io
from typing import BinaryIO
from PyPDF2 import PdfReader
from docx import Document


class ResumeExtractor:
    """Service for extracting text from resume files."""
    
    @staticmethod
    def extract_from_pdf(file_content: BinaryIO) -> str:
        """
        Extract text from a PDF file.
        
        Args:
            file_content: Binary file content
            
        Returns:
            Extracted text as string
            
        Raises:
            Exception: If PDF extraction fails
        """
        try:
            pdf_reader = PdfReader(file_content)
            text_parts = []
            
            for page in pdf_reader.pages:
                text = page.extract_text()
                if text:
                    text_parts.append(text)
            
            extracted_text = "\n".join(text_parts)
            
            if not extracted_text.strip():
                raise ValueError("No text could be extracted from the PDF")
            
            return extracted_text.strip()
        
        except Exception as e:
            raise Exception(f"Failed to extract text from PDF: {str(e)}")
    
    @staticmethod
    def extract_from_docx(file_content: BinaryIO) -> str:
        """
        Extract text from a DOCX file.
        
        Args:
            file_content: Binary file content
            
        Returns:
            Extracted text as string
            
        Raises:
            Exception: If DOCX extraction fails
        """
        try:
            doc = Document(file_content)
            text_parts = []
            
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text_parts.append(paragraph.text)
            
            # Also extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        if cell.text.strip():
                            text_parts.append(cell.text)
            
            extracted_text = "\n".join(text_parts)
            
            if not extracted_text.strip():
                raise ValueError("No text could be extracted from the DOCX")
            
            return extracted_text.strip()
        
        except Exception as e:
            raise Exception(f"Failed to extract text from DOCX: {str(e)}")
    
    @staticmethod
    def extract_text(file_content: BinaryIO, filename: str) -> str:
        """
        Extract text from a resume file (auto-detect format).
        
        Args:
            file_content: Binary file content
            filename: Original filename
            
        Returns:
            Extracted text as string
            
        Raises:
            ValueError: If file format is not supported
            Exception: If extraction fails
        """
        filename_lower = filename.lower()
        
        if filename_lower.endswith('.pdf'):
            return ResumeExtractor.extract_from_pdf(file_content)
        elif filename_lower.endswith('.docx'):
            return ResumeExtractor.extract_from_docx(file_content)
        else:
            raise ValueError(f"Unsupported file format: {filename}. Only PDF and DOCX are supported.")


# Global instance
resume_extractor = ResumeExtractor()
