"""
Debug script to inspect PDF content
Helps understand the structure of the PDF for better parsing
"""

import sys
import pdfplumber
from pathlib import Path

def debug_pdf(pdf_path: str):
    """Debug a PDF to see its structure"""
    print(f"Debugging PDF: {pdf_path}")
    print("=" * 80)
    
    try:
        with pdfplumber.open(pdf_path) as pdf:
            print(f"Total pages: {len(pdf.pages)}\n")
            
            for page_num, page in enumerate(pdf.pages):
                print(f"\n{'='*80}")
                print(f"PAGE {page_num + 1}")
                print(f"{'='*80}\n")
                
                # Extract text
                text = page.extract_text()
                print("TEXT CONTENT (first 2000 chars):")
                print("-" * 80)
                print(text[:2000] if text else "(No text found)")
                print("\n")
                
                # Extract tables
                tables = page.extract_tables()
                print(f"TABLES FOUND: {len(tables)}\n")
                
                for i, table in enumerate(tables):
                    if not table:
                        continue
                    print(f"Table {i+1} ({len(table)} rows):")
                    print("-" * 80)
                    # Show first few rows
                    for j, row in enumerate(table[:10]):
                        if row:
                            print(f"Row {j}: {row}")
                    if len(table) > 10:
                        print(f"... ({len(table) - 10} more rows)")
                    print()
                
                # Look for transaction patterns
                if text:
                    import re
                    # Look for date patterns
                    date_patterns = re.findall(r"\d{1,2}\s+\d{1,2}\s+\d{1,2}\s+\d{1,2}", text)
                    if date_patterns:
                        print(f"Date patterns found: {len(date_patterns)}")
                        print("Sample patterns:", date_patterns[:5])
                        print()
                    
                    # Look for amount patterns
                    amount_patterns = re.findall(r"\d+[,.]\d{2}", text)
                    if amount_patterns:
                        print(f"Amount patterns found: {len(amount_patterns)}")
                        print("Sample patterns:", amount_patterns[:10])
                        print()
                    
                    # Look for transaction-like lines
                    transaction_lines = []
                    for line in text.split('\n'):
                        line = line.strip()
                        # Look for lines with dates and amounts
                        if re.search(r"\d{1,2}\s+\d{1,2}\s+\d{1,2}\s+\d{1,2}", line) and re.search(r"\d+[,.]\d{2}", line):
                            transaction_lines.append(line)
                    
                    if transaction_lines:
                        print(f"Potential transaction lines: {len(transaction_lines)}")
                        print("Sample lines:")
                        for line in transaction_lines[:5]:
                            print(f"  {line[:100]}")
                        print()
                
    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python debug_pdf.py <path_to_pdf>")
        sys.exit(1)
    
    debug_pdf(sys.argv[1])

