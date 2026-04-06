"""
PDF Writer Module
Generates a clean PDF from humanized text
"""

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.colors import HexColor
import os


def create_humanized_pdf(
    text: str, 
    output_path: str, 
    title: str = "Humanized Document",
    subtitle: str = ""
) -> str:
    """
    Create a clean, professional PDF from humanized text.
    
    Args:
        text: The humanized text content
        output_path: Where to save the PDF
        title: Document title
        subtitle: Optional subtitle
        
    Returns:
        Path to the generated PDF
    """
    # Ensure output directory exists
    os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else '.', exist_ok=True)
    
    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        rightMargin=1*inch,
        leftMargin=1*inch,
        topMargin=1*inch,
        bottomMargin=1*inch
    )
    
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Title'],
        fontSize=18,
        spaceAfter=6,
        alignment=TA_CENTER,
        textColor=HexColor('#1a1a2e')
    )
    
    subtitle_style = ParagraphStyle(
        'CustomSubtitle',
        parent=styles['Normal'],
        fontSize=11,
        spaceAfter=20,
        alignment=TA_CENTER,
        textColor=HexColor('#555555'),
        italic=True
    )
    
    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['Normal'],
        fontSize=10.5,
        leading=14,
        spaceAfter=8,
        alignment=TA_JUSTIFY,
        firstLineIndent=0
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=13,
        spaceBefore=16,
        spaceAfter=8,
        textColor=HexColor('#1a1a2e')
    )
    
    elements = []
    
    # Title
    elements.append(Paragraph(title, title_style))
    if subtitle:
        elements.append(Paragraph(subtitle, subtitle_style))
    elements.append(Spacer(1, 20))
    
    # Process text into paragraphs
    paragraphs = text.split('\n')
    
    for para in paragraphs:
        para = para.strip()
        if not para:
            elements.append(Spacer(1, 6))
            continue
        
        # Detect section headings (lines in ALL CAPS or starting with Roman numerals/numbers)
        is_heading = False
        if para.isupper() and len(para) < 100:
            is_heading = True
        elif para.startswith(('I.', 'II.', 'III.', 'IV.', 'V.', 'VI.', 'VII.', 'VIII.', 'IX.', 'X.')):
            is_heading = True
        elif len(para) < 80 and not para.endswith(('.', '!', '?', ',', ';', ':')):
            # Short lines that don't end in punctuation are likely headings
            words = para.split()
            if len(words) <= 8 and words[0][0].isupper():
                is_heading = True
        
        # Escape special XML characters for ReportLab
        safe_para = para.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        
        if is_heading:
            elements.append(Paragraph(safe_para, heading_style))
        else:
            elements.append(Paragraph(safe_para, body_style))
    
    # Build PDF
    doc.build(elements)
    
    file_size = os.path.getsize(output_path)
    print(f"  📄 PDF saved: {output_path} ({file_size/1024:.1f} KB)")
    
    return output_path
