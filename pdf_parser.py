"""
PDF Parser for Desjardins Credit Card Statements
Extracts transaction data from PDF statements
"""

import re
import pdfplumber
from datetime import datetime
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)


class PDFParser:
    """Parser for Desjardins credit card statement PDFs"""
    
    def __init__(self, pdf_path: str):
        self.pdf_path = pdf_path
        self.transactions = []
        self.payments = []
        self.statement_date = None
        self.statement_month = None
        # Track seen transactions to avoid duplicates during extraction
        self._seen_transactions = set()
        
    def parse(self) -> Dict:
        """
        Parse the PDF and extract all transaction data
        Returns a dictionary with transactions, payments, and metadata
        """
        try:
            with pdfplumber.open(self.pdf_path) as pdf:
                # Extract statement date from first page
                first_page = pdf.pages[0]
                self._extract_statement_date(first_page)
                
                # Process all pages
                for page_num, page in enumerate(pdf.pages):
                    logger.info(f"Processing page {page_num + 1}")
                    self._extract_transactions(page)
                    self._extract_payments(page)
                    
        except Exception as e:
            logger.error(f"Error parsing PDF {self.pdf_path}: {str(e)}")
            raise
            
        return {
            "transactions": self.transactions,
            "payments": self.payments,
            "statement_date": self.statement_date,
            "statement_month": self.statement_month,
            "pdf_path": self.pdf_path
        }
    
    def _is_new_transaction(self, transaction: Dict) -> bool:
        """Check if this transaction has been seen before"""
        # Create a unique key from date, description, and amount
        # Normalize description for comparison
        desc = str(transaction.get('description', '')).strip().upper()
        date = transaction.get('date')
        amount = transaction.get('amount')
        
        if date and amount is not None:
            # Use date string, normalized description, and rounded amount for comparison
            key = (
                date.strftime('%Y-%m-%d'),
                desc,
                round(float(amount), 2)
            )
            
            if key in self._seen_transactions:
                return False
            
            self._seen_transactions.add(key)
            return True
        
        return True  # If we can't verify, allow it (will be caught by deduplication later)
    
    def _extract_statement_date(self, page):
        """Extract statement date from the first page"""
        text = page.extract_text()
        
        # Look for "Date du relevé" pattern
        date_pattern = r"Date du relevé.*?Jour\s+(\d+)\s+Mois\s+(\d+)\s+Année\s+(\d+)"
        match = re.search(date_pattern, text, re.IGNORECASE)
        
        if match:
            day, month, year = match.groups()
            try:
                self.statement_date = datetime(int(year), int(month), int(day))
                self.statement_month = f"{year}-{int(month):02d}"
            except ValueError:
                logger.warning(f"Could not parse statement date: {day}/{month}/{year}")
    
    def _extract_transactions(self, page):
        """Extract transaction data from a page"""
        # Try to extract tables first
        tables = page.extract_tables()
        found_in_tables = False
        
        logger.debug(f"Found {len(tables)} tables on page")
        
        for table_idx, table in enumerate(tables):
            if not table:
                continue
            
            logger.debug(f"Processing table {table_idx + 1} with {len(table)} rows")
                
            # Look for transaction table headers (multiple possible patterns)
            header_row = None
            for i, row in enumerate(table):
                if not row:
                    continue
                row_text = " ".join(str(cell) for cell in row if cell)
                # Look for various header patterns
                if any(keyword in row_text for keyword in [
                    "Date de transaction",
                    "Date d'inscription", 
                    "Description",
                    "Montant",
                    "Remises"
                ]):
                    header_row = i
                    logger.debug(f"Found header at row {i}: {row_text[:100]}")
                    break
            
            if header_row is None:
                # Try to find rows that look like transactions (have dates and amounts)
                for i, row in enumerate(table):
                    if not row:
                        continue
                    # Check if row has date-like patterns and amount-like patterns
                    row_str = " ".join(str(cell) for cell in row if cell)
                    if re.search(r"\d{1,2}\s+\d{1,2}", row_str) and re.search(r"\d+[,.]\d{2}", row_str):
                        # This might be a transaction row, process it
                        transaction = self._parse_transaction_row(row)
                        if transaction and self._is_new_transaction(transaction):
                            self.transactions.append(transaction)
                            found_in_tables = True
                continue
            
            # Process transaction rows after header
            for row_idx, row in enumerate(table[header_row + 1:], start=header_row + 1):
                if not row:
                    continue
                
                # Skip if row looks like a header or separator
                row_str = " ".join(str(cell) for cell in row if cell)
                if any(keyword in row_str for keyword in ["Date de transaction", "TOTAL", "---"]):
                    continue
                
                transaction = self._parse_transaction_row(row)
                if transaction and self._is_new_transaction(transaction):
                    self.transactions.append(transaction)
                    found_in_tables = True
                    logger.debug(f"Extracted transaction from table row {row_idx}: {transaction['description'][:30]}")
        
        # Fallback: extract from text if table extraction fails or found few transactions
        if not found_in_tables or len(self.transactions) == 0:
            text = page.extract_text()
            if text:
                logger.debug(f"Extracting from text (length: {len(text)} chars)")
                transactions_before = len(self.transactions)
                self._extract_transactions_from_text(text)
                transactions_added = len(self.transactions) - transactions_before
                if transactions_added > 0:
                    logger.info(f"Added {transactions_added} transactions from text extraction")
    
    def _parse_transaction_row(self, row: List) -> Optional[Dict]:
        """Parse a single transaction row from the table"""
        try:
            # Expected format: [Date trans J, Date trans M, Date insc J, Date insc M, Description, Location1, Location2, Remises, Montant]
            # Or simplified: [J, M, J, M, Description, Location, Remises, Montant]
            
            # Filter out None/empty cells
            cells = [str(cell).strip() if cell else "" for cell in row]
            cells = [c for c in cells if c]  # Remove empty strings
            
            if len(cells) < 6:
                return None
            
            date_trans = None
            date_insc = None
            description = None
            location_parts = []
            cashback = None
            amount = None
            
            # First, try to find dates (pattern: number number)
            date_indices = []
            for i, cell in enumerate(cells):
                if re.match(r"^\d+\s+\d+$", cell):
                    date_indices.append(i)
            
            # Should have at least 2 date cells (transaction date and registration date)
            if len(date_indices) >= 2:
                # Parse first date (transaction date)
                trans_match = re.match(r"(\d+)\s+(\d+)", cells[date_indices[0]])
                if trans_match:
                    day, month = trans_match.groups()
                    date_trans = (int(day), int(month))
                
                # Parse second date (registration date)
                insc_match = re.match(r"(\d+)\s+(\d+)", cells[date_indices[1]])
                if insc_match:
                    day, month = insc_match.groups()
                    date_insc = (int(day), int(month))
            
            # Find amount (last numeric value with decimal)
            for cell in reversed(cells):
                amount_match = re.search(r"(\d+\.\d{2})$", cell)
                if amount_match:
                    amount = float(amount_match.group(1))
                    break
            
            # Find cashback percentage
            for cell in cells:
                if "%" in cell:
                    cashback_match = re.search(r"(\d+\.?\d*)\s*%", cell)
                    if cashback_match:
                        cashback = float(cashback_match.group(1))
                        break
            
            # Find description (longest text field that's not a date, amount, or percentage)
            for i, cell in enumerate(cells):
                # Skip date cells, amount, and percentage
                if i in date_indices:
                    continue
                if re.search(r"(\d+\.\d{2})$", cell) and amount and float(re.search(r"(\d+\.\d{2})$", cell).group(1)) == amount:
                    continue
                if "%" in cell:
                    continue
                
                # This is likely description or location
                if len(cell) > 5 and not re.match(r"^\d", cell):
                    if not description:
                        description = cell
                    else:
                        # Could be location
                        location_parts.append(cell)
            
            # Combine location parts
            location = " ".join(location_parts) if location_parts else ""
            
            # Validate we have minimum required fields
            if not (date_trans and description and amount is not None):
                return None
            
            # Skip if this looks like a payment
            if "PAIEMENT" in description.upper():
                return None
            
            # Build transaction date (use statement year if available)
            year = self.statement_date.year if self.statement_date else datetime.now().year
            try:
                transaction_date = datetime(year, date_trans[1], date_trans[0])
            except ValueError:
                # Handle month overflow (e.g., if transaction is from previous year)
                if date_trans[1] > 12:
                    return None
                transaction_date = datetime(year, date_trans[1], date_trans[0])
            
            return {
                "date": transaction_date,
                "date_registration": datetime(year, date_insc[1], date_insc[0]) if date_insc else transaction_date,
                "description": description.strip(),
                "location": location.strip() if location else "",
                "cashback_percent": cashback,
                "amount": amount,
                "statement_month": self.statement_month
            }
            
        except Exception as e:
            logger.warning(f"Error parsing transaction row: {row}, Error: {str(e)}")
            return None
    
    def _extract_transactions_from_text(self, text: str):
        """Fallback: extract transactions from raw text using regex"""
        # Pattern for transaction lines - more flexible
        # Format: DD MM DD MM Description Location(s) Remises% Amount
        # Handle both comma and dot as decimal separators (French format uses comma)
        
        # Split text into lines
        lines = text.split('\n')
        year = self.statement_date.year if self.statement_date else datetime.now().year
        
        for line in lines:
            line = line.strip()
            if not line or len(line) < 20:
                continue
            
            # Handle pipe-separated format (common in PDF tables)
            if '|' in line:
                parts = [p.strip() for p in line.split('|')]
                if len(parts) >= 7:
                    # Format: DD MM | DD MM | Description | Location1 | Location2 | % | Amount
                    try:
                        # Parse dates
                        date_trans_parts = parts[0].split()
                        date_insc_parts = parts[1].split()
                        if len(date_trans_parts) >= 2 and len(date_insc_parts) >= 2:
                            day_trans, month_trans = int(date_trans_parts[0]), int(date_trans_parts[1])
                            day_insc, month_insc = int(date_insc_parts[0]), int(date_insc_parts[1])
                            
                            description = parts[2] if len(parts) > 2 else ""
                            location = " ".join(parts[3:-2]) if len(parts) > 4 else ""
                            
                            # Find percentage and amount
                            cashback_str = None
                            amount_str = None
                            for part in parts[-3:]:
                                if '%' in part:
                                    cashback_match = re.search(r"(\d+[,.]?\d*)\s*%", part)
                                    if cashback_match:
                                        cashback_str = cashback_match.group(1)
                                elif re.search(r"\d+[,.]\d{2}", part):
                                    amount_match = re.search(r"(\d+[,.]\d{2})", part)
                                    if amount_match:
                                        amount_str = amount_match.group(1)
                            
                            if cashback_str and amount_str and description and month_trans <= 12 and month_insc <= 12:
                                cashback = float(cashback_str.replace(',', '.'))
                                amount = float(amount_str.replace(',', '.'))
                                
                                if "PAIEMENT" not in description.upper():
                                    trans_year = year
                                    if self.statement_date:
                                        stmt_month = self.statement_date.month
                                        if month_trans > stmt_month:
                                            trans_year = year - 1
                                    
                                    transaction = {
                                        "date": datetime(trans_year, month_trans, day_trans),
                                        "date_registration": datetime(trans_year, month_insc, day_insc),
                                        "description": description.strip(),
                                        "location": location.strip(),
                                        "cashback_percent": cashback,
                                        "amount": amount,
                                        "statement_month": self.statement_month
                                    }
                                    if self._is_new_transaction(transaction):
                                        self.transactions.append(transaction)
                                        logger.debug(f"Extracted (pipe): {transaction['description']} - ${transaction['amount']:.2f}")
                                    continue
                    except (ValueError, IndexError, TypeError):
                        pass  # Fall through to regex patterns
            
            # Pattern: two dates (DD MM DD MM) followed by description, location, percentage, amount
            # More flexible pattern that handles various separators
            pattern = r"(\d{1,2})\s+(\d{1,2})\s+(\d{1,2})\s+(\d{1,2})\s+(.+?)\s+([A-Z][A-Z\s]+?)\s+(\d+[,.]?\d*)\s*%\s+(\d+[,.]\d{2})"
            
            match = re.search(pattern, line)
            if match:
                day_trans, month_trans, day_insc, month_insc, desc, loc, cashback_str, amount_str = match.groups()
                try:
                    # Convert comma to dot for decimal parsing
                    cashback = float(cashback_str.replace(',', '.'))
                    amount = float(amount_str.replace(',', '.'))
                    
                    # Skip if this looks like a payment or header
                    if "PAIEMENT" in desc.upper() or "Date de transaction" in line:
                        continue
                    
                    # Validate dates
                    month_trans_int = int(month_trans)
                    month_insc_int = int(month_insc)
                    day_trans_int = int(day_trans)
                    day_insc_int = int(day_insc)
                    
                    if month_trans_int > 12 or month_insc_int > 12:
                        continue
                    
                    # Handle year - if transaction month is greater than statement month, it's from previous year
                    trans_year = year
                    if self.statement_date:
                        stmt_month = self.statement_date.month
                        if month_trans_int > stmt_month:
                            trans_year = year - 1
                    
                    transaction = {
                        "date": datetime(trans_year, month_trans_int, day_trans_int),
                        "date_registration": datetime(trans_year, month_insc_int, day_insc_int),
                        "description": desc.strip(),
                        "location": loc.strip(),
                        "cashback_percent": cashback,
                        "amount": amount,
                        "statement_month": self.statement_month
                    }
                    if self._is_new_transaction(transaction):
                        self.transactions.append(transaction)
                        logger.debug(f"Extracted: {transaction['description']} - ${transaction['amount']:.2f}")
                except (ValueError, TypeError) as e:
                    logger.debug(f"Could not parse line: {line[:50]}... Error: {str(e)}")
                    continue
            
            # Alternative pattern: simpler format without explicit location
            # DD MM DD MM Description ... % Amount
            alt_pattern = r"(\d{1,2})\s+(\d{1,2})\s+(\d{1,2})\s+(\d{1,2})\s+([A-Z][A-Z0-9\s\-*]+?)\s+(\d+[,.]?\d*)\s*%\s+(\d+[,.]\d{2})(?:\s|$)"
            alt_match = re.search(alt_pattern, line)
            if alt_match and not match:  # Only use if first pattern didn't match
                day_trans, month_trans, day_insc, month_insc, desc, cashback_str, amount_str = alt_match.groups()
                try:
                    cashback = float(cashback_str.replace(',', '.'))
                    amount = float(amount_str.replace(',', '.'))
                    
                    if "PAIEMENT" in desc.upper() or "Date de transaction" in line:
                        continue
                    
                    month_trans_int = int(month_trans)
                    month_insc_int = int(month_insc)
                    day_trans_int = int(day_trans)
                    day_insc_int = int(day_insc)
                    
                    if month_trans_int > 12 or month_insc_int > 12:
                        continue
                    
                    trans_year = year
                    if self.statement_date:
                        stmt_month = self.statement_date.month
                        if month_trans_int > stmt_month:
                            trans_year = year - 1
                    
                    transaction = {
                        "date": datetime(trans_year, month_trans_int, day_trans_int),
                        "date_registration": datetime(trans_year, month_insc_int, day_insc_int),
                        "description": desc.strip(),
                        "location": "",
                        "cashback_percent": cashback,
                        "amount": amount,
                        "statement_month": self.statement_month
                    }
                    if self._is_new_transaction(transaction):
                        self.transactions.append(transaction)
                        logger.debug(f"Extracted (alt): {transaction['description']} - ${transaction['amount']:.2f}")
                except (ValueError, TypeError) as e:
                    continue
        
        logger.info(f"Extracted {len(self.transactions)} transactions from text")
    
    def _extract_payments(self, page):
        """Extract payment transactions (PAIEMENT CAISSE)"""
        text = page.extract_text()
        
        # Pattern for payments: Date Date PAIEMENT CAISSE AmountCR
        payment_pattern = r"(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+PAIEMENT\s+CAISSE.*?(\d+\.\d{2})CR"
        matches = re.finditer(payment_pattern, text, re.IGNORECASE)
        
        year = self.statement_date.year if self.statement_date else datetime.now().year
        
        for match in matches:
            day_trans, month_trans, day_insc, month_insc, amount = match.groups()
            try:
                payment = {
                    "date": datetime(year, int(month_trans), int(day_trans)),
                    "date_registration": datetime(year, int(month_insc), int(day_insc)),
                    "amount": float(amount),
                    "statement_month": self.statement_month
                }
                self.payments.append(payment)
            except ValueError:
                continue

