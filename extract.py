import csv
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

input_csv = "sahillll.csv"
output_csv = "extracted_videos.csv"

# Selenium setup
chrome_options = Options()
# Comment this if you want to see browser window:
# chrome_options.add_argument("--headless")
chrome_options.add_argument("--disable-gpu")
chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--disable-dev-shm-usage")
driver = webdriver.Chrome(options=chrome_options)

def get_video_src(url, retries=3):
    """Open Google Maps link, switch to iframe, extract <video src>"""
    for attempt in range(retries):
        try:
            driver.get(url)
            time.sleep(5)  # allow initial load

            # Switch to iframe containing the video
            iframe = WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "iframe.widget-scene-imagery-iframe"))
            )
            driver.switch_to.frame(iframe)

            # Wait for <video> tag inside iframe
            video = WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.TAG_NAME, "video"))
            )
            src = video.get_attribute("src")

            driver.switch_to.default_content()  # go back to main page
            return src
        except Exception as e:
            print(f"⚠️ Retry {attempt+1}/{retries} for {url} ({e})")
            time.sleep(3)

    driver.switch_to.default_content()
    return None

# Read input CSV
with open(input_csv, newline='', encoding='utf-8') as f:
    reader = list(csv.DictReader(f))

# Extract links
results = []
for row in reader:
    name = row["Name"].strip()
    url = row["Link"].strip()
    src = get_video_src(url)
    results.append({
        "Name": name,
        "OriginalLink": url,
        "VideoSrc": src if src else "Not Found"
    })
    print(f"{name} → {src if src else '❌ Not Found'}")

# Save output CSV
with open(output_csv, "w", newline='', encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["Name", "OriginalLink", "VideoSrc"])
    writer.writeheader()
    writer.writerows(results)

driver.quit()
print(f"\n✅ Done! Extracted video links saved in {output_csv}")
