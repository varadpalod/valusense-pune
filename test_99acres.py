import requests
import sys

API_KEY = "411f4330a34670acf73ef06b9aa98041"

# Target 99acres
target_url = "https://www.99acres.com/property-in-baner-pune-ffid"

payload = {
    'api_key': API_KEY, 
    'url': target_url, 
    'render': 'true',
    'premium': 'true',
    'country_code': 'in'
}

print(f"Fetching {target_url} via ScraperAPI...")
response = requests.get('http://api.scraperapi.com', params=payload)

with open("99acres_test.html", "w", encoding="utf-8") as f:
    f.write(response.text)

print(f"Status Code: {response.status_code}")
