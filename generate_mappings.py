"""
Generate custom merchant mappings from "Other" category transactions
Outputs Python code that can be added to config.py
"""

import pandas as pd
from collections import defaultdict

def generate_mappings(csv_path: str = "output/transactions_all.csv"):
    """Generate suggested mappings for Other category merchants"""
    df = pd.read_csv(csv_path)
    other = df[df['category'] == 'Other'].copy()
    
    if other.empty:
        print("No transactions in 'Other' category found.")
        return
    
    # Group by merchant
    merchant_groups = other.groupby('merchant').agg({
        'amount': ['sum', 'count']
    })
    
    print("# Custom merchant mappings generated from 'Other' category")
    print("# Add these to CUSTOM_MERCHANT_MAPPINGS in config.py")
    print("# Review and assign appropriate categories:")
    print()
    print("CUSTOM_MERCHANT_MAPPINGS = {")
    
    # Suggest categories based on merchant names
    category_suggestions = {
        "Personal Care": ["MAVERICK", "BARBIER", "BRINDILLE", "SP PUPS", "YOGA"],
        "Shopping": ["COSTCO", "New Balance", "Uniqlo", "SUN GLASS", "DOLLARAMA"],
        "Utilities": ["BELL CANADA"],
        "Healthcare": ["CLINIQUE", "DENTAIRE", "ORTHODONTIE"],
        "Travel": ["DUTY FREE", "ESTEREL", "AIRALO"],
        "Entertainment": ["GESTION EVENKO", "MIHKU", "BOITE A QUESTIONS", "EVENKO"],
        "Food/Desserts": ["ICONO", "GLACE", "VERGERS", "BEC CREME"],
        "Pharmacy": ["PHARMAPRIX", "JEAN COUTU", "FAMILIPRIX"],
        "Services": ["DESIGNLAMBERT", "GOOGLE"],
        "Groceries": ["VERGERS"],  # Could be groceries
    }
    
    # Group merchants by suggested category
    categorized = defaultdict(list)
    uncategorized = []
    
    for merchant in merchant_groups.index:
        merchant_upper = merchant.upper()
        found = False
        for cat, patterns in category_suggestions.items():
            if any(pattern.upper() in merchant_upper for pattern in patterns):
                categorized[cat].append((merchant, merchant_groups.loc[merchant, ('amount', 'sum')]))
                found = True
                break
        if not found:
            uncategorized.append((merchant, merchant_groups.loc[merchant, ('amount', 'sum')]))
    
    # Print categorized merchants
    for category, merchants in sorted(categorized.items()):
        print(f"    # {category} category")
        for merchant, total in sorted(merchants, key=lambda x: x[1], reverse=True):
            print(f'    "{merchant}": "{category}",')
        print()
    
    # Print uncategorized merchants
    if uncategorized:
        print("    # Uncategorized - review and assign manually")
        for merchant, total in sorted(uncategorized, key=lambda x: x[1], reverse=True):
            print(f'    # "{merchant}": "Category",  # ${total:,.2f}')
        print()
    
    print("}")
    
    print("\n" + "=" * 80)
    print("SUMMARY:")
    print("=" * 80)
    for category, merchants in sorted(categorized.items()):
        total = sum(amt for _, amt in merchants)
        print(f"{category}: {len(merchants)} merchants, ${total:,.2f}")
    
    if uncategorized:
        total = sum(amt for _, amt in uncategorized)
        print(f"Uncategorized: {len(uncategorized)} merchants, ${total:,.2f}")

if __name__ == '__main__':
    generate_mappings()

