"""
Extract text from PDF and DOCX resumes.
"""
import re
from io import BytesIO

try:
    import PyPDF2
except ImportError:
    PyPDF2 = None

try:
    from docx import Document as DocxDocument
except ImportError:
    DocxDocument = None


def extract_pdf_text(file) -> str:
    """Extract text from a PDF file. file can be file-like or path."""
    if PyPDF2 is None:
        raise ImportError("PyPDF2 is required for PDF extraction. pip install PyPDF2")
    if hasattr(file, 'read'):
        reader = PyPDF2.PdfReader(file)
    else:
        reader = PyPDF2.PdfReader(open(file, 'rb'))
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text


def extract_docx_text(file) -> str:
    """Extract text from a DOCX file."""
    if DocxDocument is None:
        raise ImportError("python-docx is required for DOCX extraction. pip install python-docx")
    if hasattr(file, 'read'):
        file.seek(0)
        doc = DocxDocument(BytesIO(file.read()))
    else:
        doc = DocxDocument(file)
    return "\n".join(p.text for p in doc.paragraphs)


def extract_resume_text(file, filename: str = "") -> str:
    """
    Extract text from resume file. Supports PDF and DOCX.
    file: file-like object or path.
    filename: optional, used to detect type if file has no name.
    """
    name = getattr(file, 'name', None) or filename or ""
    name_lower = name.lower()
    if name_lower.endswith('.pdf'):
        return extract_pdf_text(file)
    if name_lower.endswith('.docx') or name_lower.endswith('.doc'):
        return extract_docx_text(file)
    # Try PDF first (common), then DOCX
    try:
        return extract_pdf_text(file)
    except Exception:
        pass
    return extract_docx_text(file)
