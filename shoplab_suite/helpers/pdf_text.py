from pathlib import Path

from pypdf import PdfReader


# The text of a PDF file, page by page. A test checks a document by what
# it says, not by its bytes: a document carries the moment it was made,
# so no two downloads are the same file.
def pdf_text(file: Path) -> str:
    reader = PdfReader(file)
    return "\n".join(page.extract_text() for page in reader.pages)
