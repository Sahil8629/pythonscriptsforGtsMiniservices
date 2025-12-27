import pandas as pd

import os

import requests

from bs4 import BeautifulSoup
 
# ==== CONFIG ====

csv_file = r"d:\Untitled spreadsheet - Sheet1.csv"

column_link = "Image Link"

column_code = "Code"

output_dir = r"C:\Users\GTS\Downloads\New folder (4)"
 
os.makedirs(output_dir, exist_ok=True)
 
df = pd.read_csv(csv_file)
 
headers = {

    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "

                  "AppleWebKit/537.36 (KHTML, like Gecko) "

                  "Chrome/115.0 Safari/537.36"

}
 
for i, row in df.iterrows():

    url = str(row[column_link]).strip()

    code = str(row[column_code]).strip()
 
    try:

        if "flickr.com/photos" in url:

            # Step 1: get HTML page

            resp = requests.get(url, headers=headers, timeout=20)

            soup = BeautifulSoup(resp.text, "html.parser")
 
            # Step 2: extract real image URL from og:image

            meta = soup.find("meta", property="og:image")

            if not meta or not meta.get("content"):

                print(f"❌ Could not find image in {url}")

                continue
 
            img_url = meta["content"]
 
            # Step 3: download the actual image

            img_data = requests.get(img_url, headers=headers, timeout=20).content

            filepath = os.path.join(output_dir, f"{code}.jpg")
 
            with open(filepath, "wb") as f:

                f.write(img_data)
 
            print(f"✅ Downloaded Flickr image: {filepath}")

        else:

            print(f"⚠️ Skipped non-Flickr URL: {url}")
 
    except Exception as e:

        print(f"⚠️ Error with {url}: {e}")

 