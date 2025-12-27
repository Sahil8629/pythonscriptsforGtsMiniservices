import csv
import time
import requests
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import os
import chardet

# Ask user for paths
input_csv = input("📂 Enter path to input CSV: ").strip()
output_folder = input("📂 Enter path to folder to save videos: ").strip()

# Create main folder if it doesn't exist
os.makedirs(output_folder, exist_ok=True)

# Detect CSV encoding
with open(input_csv, 'rb') as f:
    raw_data = f.read()
    result = chardet.detect(raw_data)
    encoding = result['encoding']
    print(f"ℹ️ Detected CSV encoding: {encoding}")

# Selenium setup
chrome_options = Options()
# chrome_options.add_argument("--headless")  # Uncomment to hide browser
chrome_options.add_argument("--disable-gpu")
chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--disable-dev-shm-usage")
chrome_options.add_argument("--enable-unsafe-swiftshader")

driver = webdriver.Chrome(options=chrome_options)

def get_video_src(url, retries=3):
    """Open Google Maps link, switch to iframe, extract <video src>"""
    for attempt in range(retries):
        try:
            driver.get(url)
            time.sleep(5)

            iframe = WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "iframe.widget-scene-imagery-iframe"))
            )
            driver.switch_to.frame(iframe)

            video = WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.TAG_NAME, "video"))
            )
            src = video.get_attribute("src")

            driver.switch_to.default_content()
            return src
        except Exception as e:
            print(f"⚠️ Retry {attempt+1}/{retries} for {url} ({e})")
            time.sleep(3)
    driver.switch_to.default_content()
    return None

def download_video(video_url, save_path):
    """Download video from URL if not already exists"""
    if os.path.exists(save_path):
        print(f"⏩ Skipping, already exists: {save_path}")
        return
    try:
        r = requests.get(video_url, stream=True, timeout=60)
        r.raise_for_status()
        with open(save_path, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        print(f"✅ Downloaded: {save_path}")
    except Exception as e:
        print(f"❌ Failed to download {video_url} ({e})")

# Read input CSV
with open(input_csv, newline='', encoding=encoding) as f:
    reader = list(csv.DictReader(f))

results = []
for row in reader:
    name = row["Name"].strip()
    url = row["Link"].strip()
    category = row.get("Category", "").strip()
    subcategory = row.get("Subcategory", "").strip()

    print(f"\n🔗 Processing {category} > {subcategory} > {name}...")

    # Create folder structure
    folder_path = os.path.join(output_folder, category, subcategory)
    os.makedirs(folder_path, exist_ok=True)

    # Extract video
    video_src = get_video_src(url)
    video_filename = os.path.join(folder_path, f"{name}.mp4") if video_src else None

    # Download
    if video_src:
        download_video(video_src, video_filename)

    results.append({
        "Category": category,
        "Subcategory": subcategory,
        "Name": name,
        "OriginalLink": url,
        "VideoSrc": video_src if video_src else "Not Found"
    })

# Save output CSV (retry if file is locked)
output_csv = os.path.join(output_folder, "extracted_videos.csv")
for attempt in range(5):
    try:
        with open(output_csv, "w", newline='', encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["Category", "Subcategory", "Name", "OriginalLink", "VideoSrc"])
            writer.writeheader()
            writer.writerows(results)
        print(f"\n✅ Done! CSV saved at {output_csv}")
        break
    except PermissionError:
        print("⚠️ CSV file is open. Close it and retrying in 3s...")
        time.sleep(3)

driver.quit()
