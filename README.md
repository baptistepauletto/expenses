# Expense Tracker from Credit Card Statements

A Python tool to extract, categorize, and visualize expenses from Desjardins credit card PDF statements.

## Features

- Extract transaction data from PDF credit card statements
- Automatically categorize expenses based on cashback percentages and merchant patterns
- Generate CSV files for easy import into Google Sheets
- Create visualizations (charts and graphs) for expense analysis
- Aggregate data across multiple statements for monthly and yearly analysis

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create directories (they will be created automatically if missing):
   - `statements/` - Place your PDF statements here
   - `output/` - Generated CSV files and charts will be saved here

3. Place your PDF statements in the `statements/` directory

4. Run the tool:
```bash
python main.py statements/
```

## Usage

### Basic Usage

Process all PDFs in a directory:
```bash
python main.py statements/
```

Process a single PDF:
```bash
python main.py statements/statement.pdf
```

Specify custom output directory:
```bash
python main.py statements/ --output custom_output/
```

### Testing

Test the parser with a single PDF file:
```bash
python test_parser.py statements/your_statement.pdf
```

This will show you what data was extracted and how transactions were categorized.

### Debugging

If transactions are not being extracted, use the debug script to inspect the PDF structure:
```bash
python debug_pdf.py statements/your_statement.pdf
```

This will show you the raw text and table structure of the PDF, which can help identify parsing issues.

## Output

The tool generates:
- `transactions_all.csv` - All transactions with details
- `monthly_summary.csv` - Monthly totals by category
- `yearly_summary.csv` - Yearly totals by category
- **`dashboard.html`** - Interactive bento-style dashboard (open in browser)
- Charts in `output/charts/` directory:
  - Monthly expense trends
  - Category breakdown
  - Category trends over time
  - Top merchants

### Dashboard

The dashboard (`output/charts/dashboard.html`) provides:
- **Key Metrics**: Total expenses, monthly average, current month spending
- **Monthly Trends**: Line chart showing spending over time
- **Category Breakdown**: Pie chart of spending by category
- **Category Trends**: Stacked area chart showing category changes over time
- **Top Merchants**: Bar chart of your most frequented merchants
- **Daily Pattern**: Spending pattern by day of week

Simply open `dashboard.html` in your web browser for an interactive, elegant view of your expenses!

## Configuration

Edit `config.py` to customize:
- Category mappings
- Merchant name patterns
- Output directories
- Date formats

### Reducing "Other" Category Transactions

To assign specific merchants to categories:

1. **Analyze "Other" transactions:**
   ```bash
   python analyze_other.py
   ```
   This shows all merchants in the "Other" category with spending totals.

2. **Generate suggested mappings:**
   ```bash
   python generate_mappings.py
   ```
   This generates Python code with suggested category assignments.

3. **Add custom mappings to `config.py`:**
   Edit the `CUSTOM_MERCHANT_MAPPINGS` dictionary in `config.py`:
   ```python
   CUSTOM_MERCHANT_MAPPINGS = {
       "COSTCO WHOLESALE W515": "Shopping",
       "BELL CANADA (OB)": "Utilities",
       "MAVERICK": "Personal Care",
       # ... add more mappings
   }
   ```

4. **Re-run the processing:**
   ```bash
   python main.py statements/
   ```
   The transactions will now be categorized according to your custom mappings.

