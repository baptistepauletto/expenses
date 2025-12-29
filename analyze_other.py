"""
Analyze transactions in the "Other" category
Helps identify patterns for better categorization
"""

import pandas as pd
from pathlib import Path

def analyze_other_transactions(csv_path: str = "output/transactions_all.csv"):
    """Analyze transactions categorized as Other"""
    df = pd.read_csv(csv_path)
    other = df[df['category'] == 'Other'].copy()
    
    if other.empty:
        print("No transactions in 'Other' category found.")
        return
    
    print("=" * 80)
    print("ANALYSIS OF 'OTHER' CATEGORY TRANSACTIONS")
    print("=" * 80)
    print(f"\nTotal transactions: {len(other)}")
    print(f"Total amount: ${other['amount'].sum():,.2f}\n")
    
    print("\n" + "-" * 80)
    print("MERCHANTS BY TOTAL SPENDING:")
    print("-" * 80)
    merchant_summary = other.groupby('merchant').agg({
        'amount': ['sum', 'count', 'mean']
    }).round(2)
    merchant_summary.columns = ['Total', 'Count', 'Avg']
    merchant_summary = merchant_summary.sort_values('Total', ascending=False)
    
    for merchant, row in merchant_summary.iterrows():
        print(f"{merchant[:50]:<50} ${row['Total']:>8,.2f} ({int(row['Count'])} transactions, avg ${row['Avg']:.2f})")
    
    print("\n" + "-" * 80)
    print("SUGGESTED CATEGORIES (based on merchant patterns):")
    print("-" * 80)
    
    # Suggest categories based on patterns
    suggestions = {
        "Personal Care": ["MAVERICK", "BARBIER", "BRINDILLE", "SP PUPS&YOGA"],
        "Shopping/Retail": ["COSTCO", "New Balance", "Uniqlo", "SUN GLASS", "DOLLARAMA"],
        "Utilities": ["BELL CANADA"],
        "Healthcare": ["CLINIQUE", "DENTAIRE", "ORTHODONTIE"],
        "Travel": ["DUTY FREE", "ESTEREL", "AIRALO"],
        "Entertainment/Events": ["GESTION EVENKO", "MIHKU", "BOITE A QUESTIONS"],
        "Food/Desserts": ["ICONO", "GLACE", "VERGERS", "BEC CREME"],
        "Pharmacy": ["PHARMAPRIX", "JEAN COUTU", "FAMILIPRIX"],
        "Services": ["DESIGNLAMBERT", "GOOGLE"],
    }
    
    for category, patterns in suggestions.items():
        matching = []
        for merchant in merchant_summary.index:
            merchant_upper = merchant.upper()
            if any(pattern.upper() in merchant_upper for pattern in patterns):
                matching.append(merchant)
        
        if matching:
            total = other[other['merchant'].isin(matching)]['amount'].sum()
            print(f"\n{category}: ${total:,.2f}")
            for m in matching[:5]:  # Show first 5
                print(f"  - {m}")
            if len(matching) > 5:
                print(f"  ... and {len(matching) - 5} more")
    
    print("\n" + "-" * 80)
    print("ALL UNIQUE MERCHANTS (for manual review):")
    print("-" * 80)
    for i, merchant in enumerate(merchant_summary.index, 1):
        print(f"{i:3}. {merchant}")

if __name__ == '__main__':
    analyze_other_transactions()

