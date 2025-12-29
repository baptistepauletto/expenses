"""
Configuration settings for expense tracker
"""

# Category mappings based on cashback percentage
CASHBACK_TO_CATEGORY = {
    4.0: "Groceries",
    3.0: "Restaurants/Entertainment/Transport",
    1.0: "Other"
}

# Merchant name patterns for better categorization
# These are substring matches (case-insensitive)
MERCHANT_PATTERNS = {
    "Groceries": [
        "SUPER C",
        "FROMAGERIE",
        "IGA",
        "METRO",
        "PROVIGO",
        "MAXI",
        "LOBLAWS",
        "MILANO FRUITERIE",
        "EXCELSO",
        "COSTCO"
    ],
    "Restaurants": [
        "RESTAURANT",
        "CAFE",
        "BISTRO",
        "POULET",
        "MAMIE",
        "BRASSERIE",
        "BAR"
    ],
    "Entertainment": [
        "CERAMIC",
        "CINEMA",
        "THEATRE",
        "BOITE A QUESTIONS",
        "FLEURS"
    ],
    "Transport": [
        "CHRONO-RECHARGE",
        "OPUS",
        "STATION",
        "ESSENCE",
        "GAS",
    ],
    "Alcohol": [
        "SAQ",
        "LCBO",
    ],
    "Online": [
        "AMAZON",
        "PAYPAL",
    ],
    "Personal Care": [
        "MAVERICK",
        "BARBIER",
        "BRINDILLE",
        "SP PUPS&YOGA",
    ],
    "Shopping": [
        "COSTCO",
        "New Balance",
        "NewBalance.ca",
        "Uniqlo",
        "SUN GLASS",
        "DOLLARAMA",
    ],
    "Utilities": [
        "BELL CANADA",
        "BELL CANADA (OB)",
    ],
    "Healthcare": [
        "CLINIQUE",
        "DENTAIRE",
        "ORTHODONTIE",
    ],
    "Travel": [
        "DUTY FREE",
        "ESTEREL",
        "AIRALO",
    ],
    "Pharmacy": [
        "PHARMAPRIX",
        "JEAN COUTU",
        "FAMILIPRIX",
    ],
    "Food/Desserts": [
        "ICONO",
        "GLACE",
        "VERGERS",
        "BEC CREME",
    ],
}

# Exact merchant name mappings (case-insensitive)
# Use this for specific merchants that should map to a category
# Format: "exact_merchant_name": "Category"
CUSTOM_MERCHANT_MAPPINGS = {
    # Add your custom mappings here
    # Example:
    # "COSTCO WHOLESALE W515": "Shopping",
    # "BELL CANADA (OB)": "Utilities",
    # "MAVERICK": "Personal Care",
}

# Output directory settings
OUTPUT_DIR = "output"
CHARTS_DIR = "output/charts"
STATEMENTS_DIR = "statements"

# Date format
DATE_FORMAT = "%Y-%m-%d"

# CSV file names
CSV_FILES = {
    "all": "transactions_all.csv",
    "by_category": "transactions_by_category.csv",
    "monthly": "monthly_summary.csv",
    "yearly": "yearly_summary.csv",
}

