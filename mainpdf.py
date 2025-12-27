import os
import re
import csv
import requests
from bs4 import BeautifulSoup

# ---------- Helper: download a PDF ----------
def download_file(url, folder):
    os.makedirs(folder, exist_ok=True)
    filename = os.path.basename(url.split("?")[0])
    filepath = os.path.join(folder, filename)

    try:
        print(f"⬇️ Downloading: {url}")
        response = requests.get(url, stream=True, timeout=30)
        response.raise_for_status()
        with open(filepath, "wb") as f:
            for chunk in response.iter_content(1024):
                f.write(chunk)
        print(f"✅ Saved: {filepath}")
    except Exception as e:
        print(f"❌ Failed: {url} — {e}")

# ---------- Helper: scrape page for report PDFs ----------
def find_pdfs_in_page(page_url):
    print(f"🔍 Scanning page: {page_url}")
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        response = requests.get(page_url, headers=headers, timeout=30)
        response.raise_for_status()
    except Exception as e:
        print(f"⚠️ Could not fetch page {page_url} — {e}")
        return []

    soup = BeautifulSoup(response.text, "html.parser")
    found_links = []

    for tag in soup.find_all("a"):
        # Check href and data-href
        for attr in ["href", "data-href"]:
            link = tag.get(attr)
            if not link:
                continue

            # Fix relative URLs
            if link.startswith("//"):
                link = "https:" + link
            elif link.startswith("/"):
                base = "/".join(page_url.split("/")[:3])
                link = base + link

            # Match report PDFs
            if re.search(r"(CSR|ESG|Sustainability).*\.pdf", link, re.IGNORECASE):
                found_links.append(link)

    return list(set(found_links))

# ---------- Main logic ----------
def process_csv(csv_path, download_folder):
    os.makedirs(download_folder, exist_ok=True)

    with open(csv_path, newline='', encoding='utf-8') as csvfile:
        reader = csv.reader(csvfile)
        for i, row in enumerate(reader, start=1):
            if not row or not row[0].strip():
                continue

            url = row[0].strip()
            print(f"\n=== [{i}] Processing: {url} ===")

            if url.lower().endswith(".pdf"):
                # Direct PDF link
                download_file(url, download_folder)
            else:
                # Web page — find PDFs inside
                pdf_links = find_pdfs_in_page(url)
                if not pdf_links:
                    print("⚠️ No report PDFs found on this page.")
                for pdf_url in pdf_links:
                    download_file(pdf_url, download_folder)

    print("\n✅ All tasks completed.")

# ---------- Run ----------
def main():
    print("=== Bulk CSR / ESG Report Downloader ===")
    csv_path = input("Enter CSV file path: ").strip()
    download_folder = input("Enter download folder path: ").strip()

    if not os.path.isfile(csv_path):
        print("❌ CSV not found.")
        return

    process_csv(csv_path, download_folder)

if __name__ == "__main__":
    main()
