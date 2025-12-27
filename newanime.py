#!/usr/bin/env python3
"""
Interactive batch downloader for video links from CSV.
"""

import os
import re
import csv
import time
import shutil
from urllib.parse import urlparse, parse_qs
import requests

CHUNK_SIZE = 32768

def ensure_dir(path):
    if not os.path.isdir(path):
        os.makedirs(path, exist_ok=True)

def download_stream(url, dest_path, headers=None, session=None):
    if session is None:
        session = requests.Session()
    if headers is None:
        headers = {"User-Agent": "Mozilla/5.0"}
    with session.get(url, stream=True, headers=headers, timeout=60) as r:
        r.raise_for_status()
        with open(dest_path + ".part", "wb") as f:
            for chunk in r.iter_content(chunk_size=CHUNK_SIZE):
                if chunk:
                    f.write(chunk)
        shutil.move(dest_path + ".part", dest_path)
    return dest_path

def process_csv(csv_path, out_folder):
    ensure_dir(out_folder)
    session = requests.Session()
    with open(csv_path, newline='', encoding='utf-8') as csvfile:
        reader = csv.reader(csvfile)
        first = next(reader, None)
        if first is None:
            print("❌ CSV is empty.")
            return
        if len(first) >= 2 and ("link" in first[0].lower() or "filename" in first[1].lower()):
            pass  # skip header row
        else:
            csvfile.seek(0)
            reader = csv.reader(csvfile)

        for row in reader:
            if not row or len(row) < 2:
                print("⚠️ Skipping invalid row:", row)
                continue
            link, filename = row[0].strip(), row[1].strip()
            dest_path = os.path.join(out_folder, filename)
            if os.path.exists(dest_path):
                print(f"✅ Already exists: {dest_path}")
                continue
            print(f"⬇️ Downloading {filename} ...")
            try:
                download_stream(link, dest_path, session=session)
                print(f"   ✔ Saved: {dest_path}")
            except Exception as e:
                print(f"   ❌ Failed: {e}")

if __name__ == "__main__":
    csv_path = input("📂 Enter path to CSV file: ").strip('"')
    out_folder = input("📂 Enter output folder path: ").strip('"')
    process_csv(csv_path, out_folder)
