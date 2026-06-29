import pandas as pd
from pathlib import Path
import os

ROOT_DIR = Path(__file__).parent.parent
INPUT_FILE = ROOT_DIR / "data/parsed_rich_dataset.csv"
OUTPUT_FILE = ROOT_DIR / "data/unified_scraped_dataset.csv"
CIRCLE_RATES_FILE = ROOT_DIR / "data/pune_circle_rates.csv"

def main():
    print("=" * 60)
    print("CONSOLIDATING HIGH-VOLUME DATASET")
    print("=" * 60)
    
    if not INPUT_FILE.exists():
        print(f"[ERROR] Could not find the massive dataset at {INPUT_FILE}")
        return
        
    df = pd.read_csv(INPUT_FILE)
    print(f"Loaded {len(df)} properties from the master dataset.")
    
    # Load Circle Rates
    circle_rates = {}
    if CIRCLE_RATES_FILE.exists():
        cr_df = pd.read_csv(CIRCLE_RATES_FILE)
        circle_rates = dict(zip(cr_df['locality'], cr_df['baseline_price_sqft']))
        print(f"Loaded official baseline rates for {len(circle_rates)} localities.")
        
    # Inject baseline price and calculate ratio
    baselines = []
    ratios = []
    
    for _, row in df.iterrows():
        area = row.get('area', '')
        price = row.get('price', 0)
        sq_ft = row.get('square_feet', 1)
        
        # Fallback to 6000 if locality isn't explicitly in our circle rates
        baseline = circle_rates.get(area, 6000) 
        over_val = round(price / (sq_ft * baseline), 2) if sq_ft > 0 else 0
        
        baselines.append(baseline)
        ratios.append(over_val)
        
    df['baseline_price_sqft'] = baselines
    df['over_valuation_ratio'] = ratios
    
    # Save
    df.to_csv(OUTPUT_FILE, index=False)
    
    print("\n" + "=" * 60)
    print("CONSOLIDATION COMPLETE")
    print("=" * 60)
    print(f"\n> Created unified dataset: {OUTPUT_FILE.name}")
    print(f"Total records ready for Machine Learning: {len(df)}")
    
    print("\nSample data (with new Over-Valuation Ratio!):")
    print(df[['area', 'price', 'square_feet', 'baseline_price_sqft', 'over_valuation_ratio']].head())

if __name__ == "__main__":
    main()
