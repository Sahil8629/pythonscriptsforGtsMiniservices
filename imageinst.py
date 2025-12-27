import os
import re
import csv
import requests
from bs4 import BeautifulSoup
from PIL import Image
from io import BytesIO

# -----------------------------
# Helpers
# -----------------------------

def sanitize_filename(name):
    """Clean invalid filename characters"""
    return re.sub(r'[<>:"/\\|?*]', "_", name)

def download_and_convert_image(url, output_path):
    """Download and save image as JPG"""
    try:
        response = requests.get(url, stream=True, timeout=15, headers={"User-Agent": "Mozilla/5.0"})
        if response.status_code == 200:
            img = Image.open(BytesIO(response.content)).convert("RGB")
            img.save(output_path, "JPEG")
            print(f"🖼️ Saved -> {output_path}")
            return True
        else:
            print(f"❌ Failed {url} (status {response.status_code})")
    except Exception as e:
        print(f"❌ Error {url}: {e}")
    return False

def extract_first_image(insta_url, save_as, output_folder):
    """Extract first image from Instagram post and save"""
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        r = requests.get(insta_url, headers=headers, timeout=15)
    except Exception as e:
        print(f"❌ Could not open {insta_url}: {e}")
        return

    if r.status_code != 200:
        print(f"❌ Failed to open {insta_url} (status {r.status_code})")
        return

    soup = BeautifulSoup(r.text, "html.parser")

    # 1️⃣ Try og:image
    meta = soup.find("meta", property="og:image")
    if meta and meta.get("content"):
        image_url = meta["content"]
    else:
        # 2️⃣ Fallback: first <img>
        img_tag = soup.find("img")
        if img_tag and img_tag.get("src"):
            image_url = img_tag["src"]
        else:
            print(f"⚠️ No image found for {insta_url}")
            return

    safe_name = sanitize_filename(save_as)
    output_path = os.path.join(output_folder, f"{safe_name}.jpg")
    download_and_convert_image(image_url, output_path)

# -----------------------------
# Main CSV Handler
# -----------------------------

def process_csv(csv_path, output_folder):
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        for row in reader:
            if not row:
                continue
            url = row[0].strip()
            if "instagram.com/p/" in url:
                print(f"\n🔽 Extracting first image from {url}")
                extract_first_image(url, url.split("/")[-2], output_folder)
            else:
                print(f"⚠️ Skipping non-Instagram link: {url}")

# -----------------------------
# Run
# -----------------------------

if __name__ == "__main__":
    csv_file = r"D:\InstaDownloadvideos\Batch5.csv"   # 👉 your CSV file
    output_dir = r"D:\InstaDownloadvideos\Images"     # 👉 output folder
    process_csv(csv_file, output_dir)
