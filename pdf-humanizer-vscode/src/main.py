#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════╗
║          PDF HUMANIZER - Rephrasy API Integration        ║
║                                                          ║
║  Reads a PDF → Detects AI → Humanizes → Outputs new PDF ║
╚══════════════════════════════════════════════════════════╝

Usage:
    python src/main.py --input your_paper.pdf
    python src/main.py --input your_paper.pdf --detect-only
    python src/main.py --input your_paper.pdf --model v3 --style professional
"""

import argparse
import os
import sys
import time
from dotenv import load_dotenv
from colorama import init, Fore, Back, Style

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.pdf_reader import extract_text_from_pdf, split_text_into_chunks
from src.rephrasy_api import RephraslyAPI, format_detection_report
from src.pdf_writer import create_humanized_pdf

# Initialize colorama for Windows support
init()


def print_banner():
    """Print the app banner"""
    print(f"""
{Fore.CYAN}╔══════════════════════════════════════════════════════════╗
║          📝 PDF HUMANIZER - Rephrasy API                 ║
║          Detect AI → Humanize → Export PDF                ║
╚══════════════════════════════════════════════════════════╝{Style.RESET_ALL}
""")


def print_step(step_num: int, message: str):
    """Print a formatted step header"""
    print(f"\n{Fore.CYAN}{'─'*60}")
    print(f"  Step {step_num}: {message}")
    print(f"{'─'*60}{Style.RESET_ALL}\n")


def run_detection(api: RephraslyAPI, text: str) -> dict:
    """Run AI detection on text"""
    print(f"  🔍 Analyzing text ({len(text.split())} words)...")
    result = api.detect_ai(text, depth=True)
    print(format_detection_report(result))
    return result


def run_humanization(api: RephraslyAPI, chunks: list, model: str, style: str) -> str:
    """Humanize all text chunks and combine"""
    humanized_parts = []
    total_chunks = len(chunks)
    
    for i, chunk in enumerate(chunks):
        word_count = len(chunk.split())
        print(f"  📝 Processing chunk {i+1}/{total_chunks} ({word_count} words)...")
        
        result = api.humanize_with_retry(
            text=chunk,
            model=model,
            style=style,
            language="English"
        )
        
        if result["success"]:
            output_text = result["data"].get("output", chunk)
            humanized_parts.append(output_text)
            
            # Show cost info if available
            costs = result["data"].get("costs")
            flesch = result["data"].get("new_flesch_score")
            
            info_parts = []
            if flesch:
                info_parts.append(f"Readability: {flesch}")
            if costs:
                info_parts.append(f"Cost: {costs} credits")
            
            info_str = " | ".join(info_parts) if info_parts else ""
            print(f"  {Fore.GREEN}✅ Done! {info_str}{Style.RESET_ALL}")
        else:
            print(f"  {Fore.RED}❌ Failed: {result['error']}{Style.RESET_ALL}")
            print(f"  {Fore.YELLOW}⚠ Using original text for this chunk{Style.RESET_ALL}")
            humanized_parts.append(chunk)
        
        # Rate limiting - be gentle with the API
        if i < total_chunks - 1:
            print(f"  ⏳ Waiting 3s before next chunk (rate limit)...")
            time.sleep(3)
    
    return "\n\n".join(humanized_parts)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="PDF Humanizer - Detect and humanize AI text in PDFs using Rephrasy API"
    )
    parser.add_argument(
        "--input", "-i",
        required=True,
        help="Path to the input PDF file"
    )
    parser.add_argument(
        "--output", "-o",
        default=None,
        help="Path for the output PDF (default: output/humanized_<input_name>.pdf)"
    )
    parser.add_argument(
        "--detect-only", "-d",
        action="store_true",
        help="Only run AI detection, don't humanize"
    )
    parser.add_argument(
        "--model", "-m",
        default="v3",
        choices=["v3", "Undetectable Model v2", "Undetectable Model", "SEO Model"],
        help="Humanizer model to use (default: v3)"
    )
    parser.add_argument(
        "--style", "-s",
        default="professional",
        choices=["creative", "journalistic", "professional"],
        help="Writing style for v3 model (default: professional)"
    )
    parser.add_argument(
        "--chunk-size", "-c",
        type=int,
        default=500,
        help="Max words per chunk sent to API (default: 500)"
    )
    
    args = parser.parse_args()
    
    # Load environment variables
    # Look for .env in the project root (parent of src/)
    env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.env')
    load_dotenv(env_path)
    
    api_key = os.getenv("REPHRASY_API_KEY")
    if not api_key:
        print(f"{Fore.RED}❌ ERROR: No API key found!")
        print(f"   Set REPHRASY_API_KEY in your .env file{Style.RESET_ALL}")
        sys.exit(1)
    
    print_banner()
    
    # ── Step 1: Read PDF ──
    print_step(1, "Reading PDF")
    try:
        pdf_data = extract_text_from_pdf(args.input)
    except FileNotFoundError as e:
        print(f"  {Fore.RED}❌ {e}{Style.RESET_ALL}")
        sys.exit(1)
    
    if not pdf_data['full_text'].strip():
        print(f"  {Fore.RED}❌ No text could be extracted from the PDF.")
        print(f"     The PDF might be scanned images. Try OCR first.{Style.RESET_ALL}")
        sys.exit(1)
    
    total_words = len(pdf_data['full_text'].split())
    print(f"\n  📊 Total extracted: {total_words} words from {pdf_data['total_pages']} page(s)")
    
    # Initialize API
    api = RephraslyAPI(api_key)
    
    # ── Step 2: AI Detection ──
    print_step(2, "AI Detection Scan")
    
    # For detection, use the full text (or first 5000 words if very long)
    detection_text = pdf_data['full_text']
    if total_words > 5000:
        detection_text = " ".join(detection_text.split()[:5000])
        print(f"  ℹ️  Text truncated to 5000 words for detection scan")
    
    detection_result = run_detection(api, detection_text)
    
    if args.detect_only:
        print(f"\n{Fore.GREEN}✅ Detection complete. Exiting (--detect-only mode){Style.RESET_ALL}")
        return
    
    # ── Step 3: Humanize ──
    print_step(3, f"Humanizing Text (model: {args.model}, style: {args.style})")
    
    chunks = split_text_into_chunks(pdf_data['full_text'], max_words=args.chunk_size)
    print(f"  📦 Split into {len(chunks)} chunks (max {args.chunk_size} words each)\n")
    
    humanized_text = run_humanization(api, chunks, args.model, args.style)
    
    # ── Step 4: Re-scan humanized text ──
    print_step(4, "Re-scanning Humanized Text")
    
    rescan_text = humanized_text
    if len(humanized_text.split()) > 5000:
        rescan_text = " ".join(rescan_text.split()[:5000])
    
    run_detection(api, rescan_text)
    
    # ── Step 5: Generate PDF ──
    print_step(5, "Generating Output PDF")
    
    if args.output:
        output_path = args.output
    else:
        input_name = os.path.splitext(os.path.basename(args.input))[0]
        output_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "output",
            f"humanized_{input_name}.pdf"
        )
    
    create_humanized_pdf(
        text=humanized_text,
        output_path=output_path,
        title="",  # No extra title - use the paper's own content
    )
    
    # Also save raw text
    txt_path = output_path.replace('.pdf', '.txt')
    with open(txt_path, 'w', encoding='utf-8') as f:
        f.write(humanized_text)
    print(f"  📝 Text saved: {txt_path}")
    
    # ── Done! ──
    print(f"""
{Fore.GREEN}{'═'*60}
  ✅ ALL DONE!
  
  📄 Humanized PDF: {output_path}
  📝 Raw text:      {txt_path}
  
  💡 Tips:
  - Run detection again to verify: --detect-only
  - Try different styles: --style creative
  - Adjust chunk size: --chunk-size 300
{'═'*60}{Style.RESET_ALL}
""")


if __name__ == "__main__":
    main()
