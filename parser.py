"""Extract text from user-uploaded files."""
from io import BytesIO
from pathlib import Path
import fitz
from docx import Document

MAX_BYTES = 10 * 1024 * 1024
MAX_TEXT = 120_000


def extract_text(filename, data):
    if not data or len(data) > MAX_BYTES:
        raise ValueError('Select a nonempty file smaller than 10 MB.')
    ext = Path(filename).suffix.lower()
    try:
        if ext == '.pdf':
            with fitz.open(stream=data, filetype='pdf') as pdf:
                if pdf.needs_pass:
                    raise ValueError('Password-protected PDFs are not supported.')
                if len(pdf) > 50:
                    raise ValueError('The PDF must contain at most 50 pages.')
                text = '\n'.join(page.get_text(sort=True) for page in pdf)
        elif ext == '.docx':
            doc = Document(BytesIO(data))
            parts = [p.text for p in doc.paragraphs]
            parts.extend(c.text for table in doc.tables for row in table.rows for c in row.cells)
            text = '\n'.join(parts)
        elif ext == '.txt':
            text = data.decode('utf-8-sig')
        else:
            raise ValueError('Supported formats: PDF, DOCX and UTF-8 TXT.')
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError('The file could not be read. Check its format or try a different copy.') from exc
    text = text.strip()
    if not text:
        raise ValueError('No readable text found. Image-only PDFs need OCR, which this version does not include.')
    if len(text) > MAX_TEXT:
        raise ValueError('Extracted text is too long. Please upload a shorter resume.')
    return text
