"""
PDF Reader Module
Extracts text from PDF files page by page
"""

import PyPDF2
import os


def extract_text_from_pdf(pdf_path: str) -> dict:
    """
    Extract text from a PDF file.
    
    Returns:
        dict with keys:
            - 'pages': list of dicts with 'page_num' and 'text'
            - 'total_pages': int
            - 'full_text': str (all text combined)
    """
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")
    
    pages = []
    full_text = ""
    
    with open(pdf_path, 'rb') as file:
        reader = PyPDF2.PdfReader(file)
        total_pages = len(reader.pages)
        
        print(f"  📄 Found {total_pages} page(s) in PDF")
        
        for i, page in enumerate(reader.pages):
            text = page.extract_text()
            if text and text.strip():
                pages.append({
                    'page_num': i + 1,
                    'text': text.strip()
                })
                full_text += text.strip() + "\n\n"
                print(f"  ✅ Page {i+1}: {len(text.split())} words extracted")
            else:
                print(f"  ⚠️  Page {i+1}: No text found (might be an image/scan)")
    
    return {
        'pages': pages,
        'total_pages': total_pages,
        'full_text': full_text.strip()
    }


def split_text_into_chunks(text: str, max_words: int = 500) -> list:
    """
    Split text into chunks of approximately max_words words.
    Tries to split at sentence boundaries for cleaner results.
    """
    sentences = []
    current = ""
    
    for char in text:
        current += char
        if char in '.!?' and len(current) > 10:
            sentences.append(current.strip())
            current = ""
    if current.strip():
        sentences.append(current.strip())
    
    chunks = []
    current_chunk = ""
    current_word_count = 0
    
    for sentence in sentences:
        word_count = len(sentence.split())
        
        if current_word_count + word_count > max_words and current_chunk:
            chunks.append(current_chunk.strip())
            current_chunk = sentence + " "
            current_word_count = word_count
        else:
            current_chunk += sentence + " "
            current_word_count += word_count
    
    if current_chunk.strip():
        chunks.append(current_chunk.strip())
    
    return chunks
