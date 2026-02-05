"""
PDF text extraction service using PyPDF2.
"""

import io
from PyPDF2 import PdfReader
from PyPDF2.errors import PdfReadError


def extract_text_from_pdf(pdf_bytes: bytes) -> str | None:
    """
    Extract text content from a PDF file.
    
    Args:
        pdf_bytes: Raw bytes of the PDF file.
        
    Returns:
        Extracted text content, or None if extraction fails.
    """
    if not pdf_bytes:
        print("[PDF Extractor] Error: Empty PDF bytes")
        return None
    
    try:
        # Create a file-like object from bytes
        pdf_file = io.BytesIO(pdf_bytes)
        reader = PdfReader(pdf_file)
        
        num_pages = len(reader.pages)
        print(f"[PDF Extractor] Processing PDF with {num_pages} pages...")
        
        # Extract text from all pages
        text_parts = []
        for i, page in enumerate(reader.pages):
            try:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
            except Exception as e:
                print(f"[PDF Extractor] Warning: Failed to extract page {i + 1}: {e}")
                continue
        
        if not text_parts:
            print("[PDF Extractor] Warning: No text extracted from PDF (may be image-based)")
            return None
        
        full_text = "\n\n".join(text_parts)
        
        # Clean up the text
        full_text = clean_extracted_text(full_text)
        
        print(f"[PDF Extractor] Extracted {len(full_text)} characters from {len(text_parts)} pages")
        
        return full_text
        
    except PdfReadError as e:
        print(f"[PDF Extractor] Error: Invalid or corrupted PDF: {e}")
        return None
    except Exception as e:
        print(f"[PDF Extractor] Error during extraction: {e}")
        return None


def clean_extracted_text(text: str) -> str:
    """
    Clean up extracted PDF text.
    
    Args:
        text: Raw extracted text.
        
    Returns:
        Cleaned text.
    """
    # Replace multiple newlines with double newlines
    import re
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    # Replace multiple spaces with single space
    text = re.sub(r' {2,}', ' ', text)
    
    # Strip leading/trailing whitespace from each line
    lines = [line.strip() for line in text.split('\n')]
    text = '\n'.join(lines)
    
    # Remove empty lines at start/end
    text = text.strip()
    
    return text
