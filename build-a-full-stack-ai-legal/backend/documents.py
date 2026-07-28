import re
from io import BytesIO
from pathlib import Path
import fitz
from docx import Document
MAX_BYTES=15*1024*1024
class DocumentError(ValueError): pass
def extract(name, content):
    filename=re.sub(r'[^A-Za-z0-9._ -]','_',Path(name or 'contract').name).strip(' .') or 'contract'
    suffix=Path(filename).suffix.lower()
    if suffix not in {'.pdf','.docx'}: raise DocumentError('Please upload a PDF or DOCX contract.')
    if not content: raise DocumentError('The uploaded file is empty.')
    if len(content)>MAX_BYTES: raise DocumentError('File size must be 15 MB or less.')
    try:
        if suffix=='.pdf':
            doc=fitz.open(stream=content,filetype='pdf'); text='\n'.join(p.get_text() for p in doc); doc.close()
        else: text='\n'.join(p.text for p in Document(BytesIO(content)).paragraphs)
    except Exception as exc: raise DocumentError('This is not a readable PDF or DOCX file.') from exc
    text=re.sub(r'\n{3,}','\n\n',text).strip()
    if len(text)<30: raise DocumentError('No readable contract text was found.')
    return filename,text
