import csv
import os
import re
import time
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed

csv_file = "amanvideo.csv"
output_folder = "videos"
os.makedirs(output_folder, exist_ok=True)

# Remove illegal filename characters
def sanitize_filename(name):
    return re.sub(r'[\\/*?:"<>|]', "_", name)

def download_video(row, retries=5):
    url = row["Link"].strip().replace('src="', "").replace('"', "")
    name = sanitize_filename(row["Name"].strip().replace(" ", "_"))
    filename = os.path.join(output_folder, f"{name}.mp4")

    if os.path.exists(filename):
        return f"⏩ Skipped (exists): {filename}"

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

# Parallel downloads (reduce workers to avoid 429)
max_workers = 3
with ThreadPoolExecutor(max_workers=max_workers) as executor:
    futures = {executor.submit(download_video, row): row for row in reader}
    for future in as_completed(futures):
        print(future.result())