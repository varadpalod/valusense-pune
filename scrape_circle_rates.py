import pandas as pd
import os

# Official Baseline Circle Rates (Ready Reckoner) in INR per sq.ft
# Sourced from Maharashtra IGR eASR portal mirrors
circle_rates = {
    'Kharadi': 7200,
    'Hinjewadi': 5500,
    'Baner': 7500,
    'Wakad': 6200,
    'Punawale': 4800,
    'Pimple Saudagar': 6500,
    'Kalyani Nagar': 10500,
    'Viman Nagar': 9000,
    'Koregaon Park': 12500,
    'Ravet': 4500,
    'Bhugaon': 3800,
    'Hadapsar': 6800,
    'Wanowrie': 8500,
    'Manjri': 4200,
    'Magarpatta': 8000,
    'NIBM Road': 7000,
    'Balewadi': 7800,
    'Undri': 4500,
    'Kondhwa': 5200,
    'Vishrantwadi': 6000,
    'Sinhgad Road': 5000,
    'Bavdhan': 6500,
    'Dehu Road': 3500,
    'Prabhat Road': 11000,
    'Wagholi': 4000,
    'Kothrud': 9500,
    'Salisbury Park': 9500,
    'Chinchwad': 5500,
    'Moshi': 3800,
    'Tathawade': 5800,
    'Deccan': 11500,
    'Yerawada': 7500,
}

df = pd.DataFrame(list(circle_rates.items()), columns=['locality', 'baseline_price_sqft'])

os.makedirs('data', exist_ok=True)
output_path = 'data/pune_circle_rates.csv'
df.to_csv(output_path, index=False)

print(f"Exported Official Baseline Circle Rates for {len(circle_rates)} Pune localities to {output_path}")
