"""
Expense Processor
Categorizes and processes transaction data
"""

import pandas as pd
from typing import List, Dict
import re
import logging
from config import CASHBACK_TO_CATEGORY, MERCHANT_PATTERNS, CUSTOM_MERCHANT_MAPPINGS

logger = logging.getLogger(__name__)


class ExpenseProcessor:
    """Process and categorize expense transactions"""
    
    def __init__(self):
        self.transactions = []
        self.df = None
        
    def add_transactions(self, transactions: List[Dict]):
        """Add transactions from a parsed statement"""
        self.transactions.extend(transactions)
    
    def process(self) -> pd.DataFrame:
        """
        Process all transactions: categorize, clean, and return DataFrame
        """
        if not self.transactions:
            logger.warning("No transactions to process")
            return pd.DataFrame()
        
        # Convert to DataFrame
        self.df = pd.DataFrame(self.transactions)
        
        logger.info(f"Processing {len(self.df)} transactions (before deduplication)")
        
        # Ensure date is datetime
        if 'date' in self.df.columns:
            self.df['date'] = pd.to_datetime(self.df['date'])
        
        # Clean merchant names first (needed for deduplication)
        self.df['merchant_clean'] = self.df['description'].apply(self._clean_merchant_name)
        
        # Add category column
        self.df['category'] = self.df.apply(self._categorize_transaction, axis=1)
        
        # Remove duplicates based on date, merchant, and amount
        # This handles cases where the same transaction appears multiple times
        # (e.g., extracted from both table and text, or appears on multiple pages)
        duplicates_before = len(self.df)
        self.df = self.df.drop_duplicates(
            subset=['date', 'merchant_clean', 'amount'],
            keep='first'  # Keep the first occurrence
        )
        duplicates_removed = duplicates_before - len(self.df)
        
        if duplicates_removed > 0:
            logger.info(f"Removed {duplicates_removed} duplicate transactions")
        
        # Sort by date
        self.df = self.df.sort_values('date').reset_index(drop=True)
        
        logger.info(f"Final transaction count: {len(self.df)}")
        
        return self.df
    
    def _categorize_transaction(self, row: pd.Series) -> str:
        """
        Categorize a transaction based on cashback % and merchant patterns
        """
        description = str(row.get('description', ''))
        description_upper = description.upper()
        cashback = row.get('cashback_percent')
        
        # First, check exact custom merchant mappings (highest priority)
        if description in CUSTOM_MERCHANT_MAPPINGS:
            return CUSTOM_MERCHANT_MAPPINGS[description]
        # Also check case-insensitive
        for merchant, category in CUSTOM_MERCHANT_MAPPINGS.items():
            if merchant.upper() == description_upper:
                return category
        
        # Second, try merchant name patterns (substring matches)
        category = self._categorize_by_merchant(description_upper)
        if category:
            return category
        
        # Third, use cashback percentage
        if cashback is not None:
            category = CASHBACK_TO_CATEGORY.get(float(cashback))
            if category:
                # Further refine 3% category
                if category == "Restaurants/Entertainment/Transport":
                    return self._refine_3_percent_category(description_upper)
                return category
        
        # Default
        return "Uncategorized"
    
    def _categorize_by_merchant(self, description: str) -> str:
        """Categorize based on merchant name patterns"""
        for category, patterns in MERCHANT_PATTERNS.items():
            for pattern in patterns:
                if pattern.upper() in description:
                    return category
        return None
    
    def _refine_3_percent_category(self, description: str) -> str:
        """Refine the 3% cashback category into more specific categories"""
        desc_upper = description.upper()
        
        # Check for restaurant keywords
        restaurant_keywords = ["RESTAURANT", "CAFE", "BISTRO", "POULET", "MAMIE", "FOOD"]
        if any(keyword in desc_upper for keyword in restaurant_keywords):
            return "Restaurants"
        
        # Check for entertainment keywords
        entertainment_keywords = ["CERAMIC", "CINEMA", "THEATRE", "ENTERTAINMENT"]
        if any(keyword in desc_upper for keyword in entertainment_keywords):
            return "Entertainment"
        
        # Check for transport keywords
        transport_keywords = ["CHRONO-RECHARGE", "OPUS", "STATION", "ESSENCE", "GAS", "UBER", "TAXI"]
        if any(keyword in desc_upper for keyword in transport_keywords):
            return "Transport"
        
        # Default to Restaurants (most common 3% category)
        return "Restaurants"
    
    def _clean_merchant_name(self, description: str) -> str:
        """Clean and normalize merchant name"""
        if pd.isna(description):
            return ""
        
        # Remove extra whitespace
        cleaned = re.sub(r'\s+', ' ', str(description).strip())
        
        # Remove location suffixes if they're redundant
        # (e.g., "SUPER C ST-HUBERT-BOUC MONTREAL QC" -> "SUPER C ST-HUBERT-BOUC")
        cleaned = re.sub(r'\s+(MONTREAL|TORONTO|VERDUN|MAGOG|QC|ON)\s*$', '', cleaned, flags=re.IGNORECASE)
        
        return cleaned
    
    def get_monthly_summary(self) -> pd.DataFrame:
        """Get monthly totals by category"""
        if self.df is None or self.df.empty:
            return pd.DataFrame()
        
        # Group by month and category
        self.df['year_month'] = self.df['date'].dt.to_period('M')
        
        monthly = self.df.groupby(['year_month', 'category'])['amount'].sum().reset_index()
        monthly = monthly.pivot(index='year_month', columns='category', values='amount').fillna(0)
        monthly = monthly.reset_index()
        monthly['year_month'] = monthly['year_month'].astype(str)
        
        return monthly
    
    def get_yearly_summary(self) -> pd.DataFrame:
        """Get yearly totals by category"""
        if self.df is None or self.df.empty:
            return pd.DataFrame()
        
        yearly = self.df.groupby('category')['amount'].sum().reset_index()
        yearly = yearly.sort_values('amount', ascending=False)
        
        return yearly
    
    def get_category_breakdown(self) -> pd.DataFrame:
        """Get detailed breakdown by category"""
        if self.df is None or self.df.empty:
            return pd.DataFrame()
        
        breakdown = self.df.groupby(['category', 'merchant_clean']).agg({
            'amount': ['sum', 'count']
        }).reset_index()
        breakdown.columns = ['category', 'merchant', 'total_amount', 'transaction_count']
        breakdown = breakdown.sort_values(['category', 'total_amount'], ascending=[True, False])
        
        return breakdown
    
    def get_top_merchants(self, n: int = 20) -> pd.DataFrame:
        """Get top N merchants by total spending"""
        if self.df is None or self.df.empty:
            return pd.DataFrame()
        
        top_merchants = self.df.groupby('merchant_clean').agg({
            'amount': ['sum', 'count']
        }).reset_index()
        top_merchants.columns = ['merchant', 'total_amount', 'transaction_count']
        top_merchants = top_merchants.sort_values('total_amount', ascending=False).head(n)
        
        return top_merchants

