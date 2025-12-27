import os
import csv
import requests
from urllib.parse import urlparse
from requests.exceptions import RequestException

def safe_filename(url):
    """Extract a filename from URL or generate a safe fallback."""
    parsed = urlparse(url)
    name = os.path.basename(parsed.path)
    if not name:
        name = "file.pdf"
    if not name.lower().endswith(".pdf"):
        name += ".pdf"
    return name.replace(" ", "_")

def download_pdf(url, save_path):
    """Download a PDF with error handling."""
    try:
        response = requests.get(url, timeout=20)
        if response.status_code == 200 and "pdf" in response.headers.get("Content-Type", "").lower():
            with open(save_path, "wb") as f:
                f.write(response.content)
            print(f"Downloaded: {save_path}")
        else:
            print(f"Skipping (Not a PDF or bad response): {url}")
    except RequestException as e:
        print(f"Error downloading {url}: {e}")

def main():
    csv_path = input("Enter the CSV file path: ").strip()
    output_root = input("Enter the output folder path: ").strip()

    if not os.path.exists(output_root):
        os.makedirs(output_root)

    with open(csv_path, "r", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            sector = row.get("Sector")
            link = row.get("Link")

            if not sector or not link:
                print("Skipping row (missing data):", row)
                continue

            # Create folder for the Sector
            sector_folder = os.path.join(output_root, sector)
            os.makedirs(sector_folder, exist_ok=True)

            filename = safe_filename(link)
            save_path = os.path.join(sector_folder, filename)

            download_pdf(link, save_path)

    print("\nCompleted downloading all PDFs.")

if __name__ == "__main__":
    main()
