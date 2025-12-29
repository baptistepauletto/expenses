"""
Test script for PDF parser
Run this to test parsing with your PDF files
"""

import sys
from pathlib import Path
from pdf_parser import PDFParser
from expense_processor import ExpenseProcessor

def test_parser(pdf_path: str):
    """Test the PDF parser with a single file"""
    print(f"Testing parser with: {pdf_path}")
    print("-" * 60)
    
    try:
        parser = PDFParser(pdf_path)
        result = parser.parse()
        
        transactions = result.get('transactions', [])
        payments = result.get('payments', [])
        
        print(f"\nStatement Date: {result.get('statement_date')}")
        print(f"Statement Month: {result.get('statement_month')}")
        print(f"\nExtracted {len(transactions)} transactions")
        print(f"Extracted {len(payments)} payments")
        
        if transactions:
            print("\nFirst 5 transactions:")
            for i, trans in enumerate(transactions[:5], 1):
                print(f"\n{i}. {trans.get('date')} - {trans.get('description')}")
                print(f"   Amount: ${trans.get('amount'):.2f}")
                print(f"   Cashback: {trans.get('cashback_percent')}%")
                print(f"   Location: {trans.get('location')}")
        
        # Test processing
        if transactions:
            print("\n" + "-" * 60)
            print("Testing expense processor...")
            processor = ExpenseProcessor()
            processor.add_transactions(transactions)
            df = processor.process()
            
            print(f"\nProcessed {len(df)} transactions")
            print(f"\nCategories found:")
            if 'category' in df.columns:
                category_counts = df['category'].value_counts()
                for cat, count in category_counts.items():
                    total = df[df['category'] == cat]['amount'].sum()
                    print(f"  {cat}: {count} transactions, ${total:,.2f}")
        
        print("\n✓ Test completed successfully!")
        return True
        
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python test_parser.py <path_to_pdf>")
        sys.exit(1)
    
    pdf_path = sys.argv[1]
    success = test_parser(pdf_path)
    sys.exit(0 if success else 1)

