"""
Main CLI Application
Entry point for expense tracker
"""

import argparse
import sys
import logging
from pathlib import Path
from typing import List
from pdf_parser import PDFParser
from expense_processor import ExpenseProcessor
from data_manager import DataManager
from visualizer import Visualizer
from dashboard import Dashboard
from config import OUTPUT_DIR, CHARTS_DIR

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def find_pdf_files(path: Path) -> List[Path]:
    """Find all PDF files in a directory or return single PDF file"""
    path = Path(path)
    
    if path.is_file() and path.suffix.lower() == '.pdf':
        return [path]
    elif path.is_dir():
        pdf_files = list(path.glob('*.pdf'))
        pdf_files.extend(path.glob('*.PDF'))
        return sorted(pdf_files)
    else:
        logger.error(f"Path does not exist or is not a PDF/directory: {path}")
        return []


def process_statements(pdf_files: List[Path], output_dir: str = OUTPUT_DIR):
    """Process all PDF statements and generate reports"""
    if not pdf_files:
        logger.error("No PDF files found to process")
        return False
    
    logger.info(f"Found {len(pdf_files)} PDF file(s) to process")
    
    # Initialize components
    processor = ExpenseProcessor()
    data_manager = DataManager(output_dir)
    visualizer = Visualizer(CHARTS_DIR)
    dashboard = Dashboard(CHARTS_DIR)
    
    # Process each PDF
    total_transactions = 0
    for pdf_file in pdf_files:
        logger.info(f"Processing: {pdf_file.name}")
        try:
            parser = PDFParser(str(pdf_file))
            result = parser.parse()
            
            transactions = result.get('transactions', [])
            payments = result.get('payments', [])
            
            logger.info(f"  Extracted {len(transactions)} transactions and {len(payments)} payments")
            
            processor.add_transactions(transactions)
            total_transactions += len(transactions)
            
        except Exception as e:
            logger.error(f"Error processing {pdf_file.name}: {str(e)}", exc_info=True)
            continue
    
    if total_transactions == 0:
        logger.warning("No transactions extracted from PDFs")
        return False
    
    logger.info(f"Total transactions extracted: {total_transactions}")
    
    # Process all transactions
    logger.info("Processing and categorizing transactions...")
    df = processor.process()
    logger.info(f"Processed {len(df)} transactions")
    
    # Show summary
    if not df.empty:
        logger.info("\n=== EXPENSE SUMMARY ===")
        yearly = processor.get_yearly_summary()
        if not yearly.empty:
            total = yearly['amount'].sum()
            logger.info(f"Total expenses: ${total:,.2f}")
            logger.info("\nBy category:")
            for _, row in yearly.iterrows():
                pct = (row['amount'] / total) * 100
                logger.info(f"  {row['category']}: ${row['amount']:,.2f} ({pct:.1f}%)")
    
    # Export data
    logger.info("\nExporting data to CSV files...")
    data_manager.export_all(processor)
    
    # Create visualizations
    logger.info("\nCreating visualizations...")
    try:
        visualizer.create_all_charts(processor)
    except Exception as e:
        logger.warning(f"Error creating visualizations: {str(e)}", exc_info=True)
    
    # Create dashboard
    logger.info("\nCreating dashboard...")
    try:
        dashboard_path = dashboard.create_dashboard(processor)
        logger.info(f"Dashboard created: {dashboard_path}")
    except Exception as e:
        logger.warning(f"Error creating dashboard: {str(e)}", exc_info=True)
    
    logger.info(f"\n✓ Processing complete! Output saved to: {output_dir}")
    logger.info(f"📊 Open dashboard.html in your browser to view the interactive dashboard!")
    return True


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Extract and analyze expenses from credit card PDF statements',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        'path',
        type=str,
        help='Path to PDF file or directory containing PDF statements'
    )
    
    parser.add_argument(
        '--output',
        type=str,
        default=OUTPUT_DIR,
        help=f'Output directory for CSV files and charts (default: {OUTPUT_DIR})'
    )
    
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Find PDF files
    pdf_files = find_pdf_files(args.path)
    
    if not pdf_files:
        logger.error("No PDF files found. Please check the path.")
        sys.exit(1)
    
    # Process statements
    success = process_statements(pdf_files, args.output)
    
    if not success:
        sys.exit(1)


if __name__ == '__main__':
    main()

