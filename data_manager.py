"""
Data Manager
Handles CSV export and file management
"""

import pandas as pd
import os
from pathlib import Path
from typing import Optional
import logging
from config import OUTPUT_DIR, CSV_FILES, DATE_FORMAT

logger = logging.getLogger(__name__)


class DataManager:
    """Manages data export to CSV files"""
    
    def __init__(self, output_dir: str = OUTPUT_DIR):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
    def export_all_transactions(self, df: pd.DataFrame, filename: Optional[str] = None):
        """Export all transactions to CSV"""
        if df is None or df.empty:
            logger.warning("No transactions to export")
            return
        
        filename = filename or CSV_FILES["all"]
        filepath = self.output_dir / filename
        
        # Select and order columns
        export_df = df.copy()
        
        # Ensure we have the right columns
        columns_to_export = ['date', 'merchant_clean', 'category', 'amount', 
                           'location', 'cashback_percent', 'statement_month']
        
        # Only include columns that exist
        available_columns = [col for col in columns_to_export if col in export_df.columns]
        export_df = export_df[available_columns]
        
        # Rename for clarity
        export_df = export_df.rename(columns={
            'merchant_clean': 'merchant',
            'cashback_percent': 'cashback_percent'
        })
        
        # Format date
        if 'date' in export_df.columns:
            export_df['date'] = export_df['date'].dt.strftime(DATE_FORMAT)
        
        export_df.to_csv(filepath, index=False, encoding='utf-8-sig')
        logger.info(f"Exported {len(export_df)} transactions to {filepath}")
        
    def export_by_category(self, breakdown_df: pd.DataFrame, filename: Optional[str] = None):
        """Export category breakdown to CSV"""
        if breakdown_df is None or breakdown_df.empty:
            logger.warning("No category breakdown to export")
            return
        
        filename = filename or CSV_FILES["by_category"]
        filepath = self.output_dir / filename
        
        breakdown_df.to_csv(filepath, index=False, encoding='utf-8-sig')
        logger.info(f"Exported category breakdown to {filepath}")
        
    def export_monthly_summary(self, monthly_df: pd.DataFrame, filename: Optional[str] = None):
        """Export monthly summary to CSV"""
        if monthly_df is None or monthly_df.empty:
            logger.warning("No monthly summary to export")
            return
        
        filename = filename or CSV_FILES["monthly"]
        filepath = self.output_dir / filename
        
        monthly_df.to_csv(filepath, index=False, encoding='utf-8-sig')
        logger.info(f"Exported monthly summary to {filepath}")
        
    def export_yearly_summary(self, yearly_df: pd.DataFrame, filename: Optional[str] = None):
        """Export yearly summary to CSV"""
        if yearly_df is None or yearly_df.empty:
            logger.warning("No yearly summary to export")
            return
        
        filename = filename or CSV_FILES["yearly"]
        filepath = self.output_dir / filename
        
        yearly_df.to_csv(filepath, index=False, encoding='utf-8-sig')
        logger.info(f"Exported yearly summary to {filepath}")
        
    def export_all(self, processor):
        """
        Export all data files from an ExpenseProcessor instance
        """
        if processor.df is None or processor.df.empty:
            logger.warning("No data to export")
            return
        
        # Export all transactions
        self.export_all_transactions(processor.df)
        
        # Export category breakdown
        breakdown = processor.get_category_breakdown()
        self.export_by_category(breakdown)
        
        # Export monthly summary
        monthly = processor.get_monthly_summary()
        self.export_monthly_summary(monthly)
        
        # Export yearly summary
        yearly = processor.get_yearly_summary()
        self.export_yearly_summary(yearly)
        
        logger.info(f"All data exported to {self.output_dir}")

