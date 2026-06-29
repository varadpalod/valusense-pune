import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import pandas as pd
import time
import os
import sys

if len(sys.argv) > 1:
    locality = sys.argv[1]
else:
    locality = "Hinjewadi"

output_file = f"scrape/magicbricks_{locality.lower()}_new.csv"

print(f"Starting undetected {locality} scraper...")

options = uc.ChromeOptions()
options.add_argument("--start-maximized")
# Do not run headless, undetected_chromedriver works best visible

# Rely on undetected_chromedriver to bypass Cloudflare and match installed Chrome version 149
driver = uc.Chrome(options=options, version_main=149)

data = []

try:
    url = f"https://www.magicbricks.com/property-for-sale/residential-real-estate?proptype=Multistorey-Apartment,Builder-Floor-Apartment,Penthouse,Studio-Apartment,Residential-House,Villa&cityName=Pune&Locality={locality}"
    driver.get(url)
    
    # Wait for cards to load
    wait = WebDriverWait(driver, 20)
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ".mb-srp__card")))
    print("Page loaded")
    
    # Scroll and collect
    last_count = 0
    no_change_count = 0
    
    for scroll in range(30):
        # Allow page to settle
        time.sleep(3)
        
        # Get all cards
        cards = driver.find_elements(By.CSS_SELECTOR, ".mb-srp__card")
        
        for i in range(len(cards)):
            try:
                # Re-fetch to avoid StaleElementReferenceException
                current_cards = driver.find_elements(By.CSS_SELECTOR, ".mb-srp__card")
                if i >= len(current_cards):
                    break
                card = current_cards[i]
                
                # Use Javascript to extract text to completely bypass StaleElementReference exceptions
                title = driver.execute_script("var el = arguments[0].querySelector('.mb-srp__card--title'); return el ? el.innerText : 'N/A';", card).strip()
                link = driver.execute_script("var el = arguments[0].querySelector('.mb-srp__card--title'); return el ? el.href : '';", card)
                price = driver.execute_script("var el = arguments[0].querySelector('.mb-srp__card__price--amount'); return el ? el.innerText : 'N/A';", card).strip()
                area = driver.execute_script("var el = arguments[0].querySelector('.mb-srp__card__summary--value'); return el ? el.innerText : 'N/A';", card).strip()
                
                # Check if already exists
                if link and not any(d['Link'] == link for d in data):
                    data.append({
                        'Title': title,
                        'Price': price,
                        'Area': area,
                        'Link': link
                    })
            except Exception as e:
                # Silently skip errors to avoid flooding terminal
                continue
        
        current_count = len(data)
        print(f"Scroll {scroll + 1}/30: {current_count} properties extracted")
        
        # Check if we're stuck
        if current_count == last_count:
            no_change_count += 1
            if no_change_count >= 3:
                print("No new properties found, stopping...")
                break
        else:
            no_change_count = 0
        
        last_count = current_count
        
        # Scroll down
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        
        # Save checkpoint every 5 scrolls
        if (scroll + 1) % 5 == 0 and data:
            df_temp = pd.DataFrame(data)
            df_temp.to_csv(output_file, index=False)
            print(f"Saved {len(data)} properties checkpoint")
    
except Exception as e:
    print(f"Error: {e}")
finally:
    # Final save
    if data:
        df = pd.DataFrame(data)
        df.to_csv(output_file, index=False)
        print(f"\nDONE! Saved {len(df)} properties to {output_file}")
    else:
        print("\nNo data collected")
    
    try:
        driver.quit()
    except:
        pass
