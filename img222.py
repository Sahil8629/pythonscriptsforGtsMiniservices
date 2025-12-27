import os
import re
import requests
import pandas as pd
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

def extract_first_image(insta_url, output_path):
    """Extract first image from Instagram post and save"""
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        r = requests.get(insta_url, headers=headers, timeout=15)
    except Exception as e:
        print(f"❌ Could not open {insta_url}: {e}")
        return False

    if r.status_code != 200:
        print(f"❌ Failed to open {insta_url} (status {r.status_code})")
        return False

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
            return False

    return download_and_convert_image(image_url, output_path)

# -----------------------------
# Main CSV Handler
# -----------------------------

def process_csv(csv_path, output_folder):
    os.makedirs(output_folder, exist_ok=True)

    try:
        df = pd.read_csv(csv_path, encoding="utf-8")
    except UnicodeDecodeError:
        print("⚠️ UTF-8 failed, trying latin1 encoding...")
        df = pd.read_csv(csv_path, encoding="latin1")

    if not {"Image Link", "Code"}.issubset(df.columns):
        print("❌ CSV must have columns: 'Image Link' and 'Code'")
        return

    for idx, row in df.iterrows():
        url = str(row["Image Link"]).strip()
        code = str(row["Code"]).strip()
        if not url or not code:
            continue

        safe_name = sanitize_filename(code)
        output_path = os.path.join(output_folder, f"{safe_name}.jpg")

        print(f"\n🔽 Extracting first image from {url} as {safe_name}.jpg")
        extract_first_image(url, output_path)

    print("\n✅ All downloads completed!")

# -----------------------------
# Run
# -----------------------------

if __name__ == "__main__":
    csv_file = input("📂 Enter the full path of the CSV file: ").strip('"').strip()
    output_dir = input("📁 Enter the output folder path: ").strip('"').strip()

    if not os.path.exists(csv_file):
        print(f"❌ File '{csv_file}' not found.")
    else:
        process_csv(csv_file, output_dir)
