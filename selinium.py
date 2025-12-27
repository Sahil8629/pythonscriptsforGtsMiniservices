import csv
import os
import re
import time
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

csv_file = "sahillll.csv"  # CSV should have columns: Name, Link
output_folder = "videos"
os.makedirs(output_folder, exist_ok=True)

# Selenium setup (headless browser)
chrome_options = Options()
chrome_options.add_argument("--headless")
chrome_options.add_argument("--disable-gpu")
chrome_options.add_argument("--no-sandbox")
driver = webdriver.Chrome(options=chrome_options)

# Clean filename
def sanitize_filename(name):
    return re.sub(r'[\\/*?:"<>|]', "_", name)

def get_video_src(url):
    """Open Google Maps short link and extract video <src>"""
    driver.get(url)

    try:
        video = WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.TAG_NAME, "video"))
        )
        src = video.get_attribute("src")
        return src
    except Exception as e:
        print(f"❌ Could not extract video from {url}: {e}")
        return None

def download_video(row, retries=5):
    name = sanitize_filename(row["Name"].strip().replace(" ", "_"))
    filename = os.path.join(output_folder, f"{name}.mp4")

    if os.path.exists(filename):
        return f"⏩ Skipped (exists): {filename}"

    url = get_video_src(row["Link"].strip())
    if not url:
        return f"❌ No video found for {row['Name']}"

    for attempt in range(1, retries + 1):
        try:
            response = requests.get(url, stream=True, timeout=60)
            if response.status_code == 429:
                wait = 2 ** attempt
                print(f"⚠️ 429 Too Many Requests for {name}, retrying in {wait}s...")
                time.sleep(wait)
                continue

            response.raise_for_status()

            with open(filename, "wb") as video_file:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        video_file.write(chunk)

            return f"✅ Downloaded: {filename}"

        except Exception as e:
            if attempt == retries:
                return f"❌ Failed {name}: {e}"
            else:
                wait = 2 ** attempt
                print(f"⚠️ Error downloading {name}, retrying in {wait}s...")
                time.sleep(wait)

# Read CSV
with open(csv_file, newline='', encoding='utf-8') as f:
    reader = list(csv.DictReader(f))

# Parallel downloads
max_workers = 2  # keep small to avoid rate limits
with ThreadPoolExecutor(max_workers=max_workers) as executor:
    futures = {executor.submit(download_video, row): row for row in reader}
    for future in as_completed(futures):
        print(future.result())

driver.quit()
