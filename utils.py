import os
import re
import uuid
from typing import List, Dict
import pypdf

def load_pdf(file_path: str) -> str:
    """Extracts text from a PDF file."""
    text = ""
    try:
        reader = pypdf.PdfReader(file_path)
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    except Exception as e:
        print(f"Error reading PDF {file_path}: {e}")
        return ""
    return text

def load_text_file(file_path: str) -> str:
    """Reads text from a plain text file."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        print(f"Error reading text file {file_path}: {e}")
        return ""

def clean_text(text: str) -> str:
    """Basic text cleaning."""
    # Remove multiple newlines
    text = re.sub(r'\n+', '\n', text)
    # Remove multiple spaces
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def chunk_text(text: str, source: str, chunk_size: int = 250, overlap: int = 50) -> List[Dict]:
    """
    Splits text into chunks with overlap.
    Returns a list of dicts: {'id': uuid, 'text': str, 'source': str}
    """
    words = text.split()
    chunks = []
    
    if not words:
        return chunks

    for i in range(0, len(words), chunk_size - overlap):
        chunk_words = words[i : i + chunk_size]
        chunk_text = " ".join(chunk_words)
        
        # Don't create very small chunks at the end
        if len(chunk_words) < 50 and len(chunks) > 0:
            continue

        chunks.append({
            'chunk_id': str(uuid.uuid4()),
            'text': chunk_text,
            'source': source
        })
        
    return chunks

def process_document(file_path: str) -> List[Dict]:
    """Orchestrates loading, cleaning, and chunking."""
    if file_path.lower().endswith('.pdf'):
        raw_text = load_pdf(file_path)
    else:
        raw_text = load_text_file(file_path)
    
    if not raw_text:
        return []

    cleaned_text = clean_text(raw_text)
    return chunk_text(cleaned_text, source=os.path.basename(file_path))
