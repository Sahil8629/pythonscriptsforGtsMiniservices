import os
import csv
import requests
from urllib.parse import urlparse, unquote
from requests.exceptions import RequestException
import re

def sanitize_filename(name):
    """Remove characters Windows doesn't allow in filenames."""
    return re.sub(r'[<>:"/\\|?*]', '_', name)

def safe_filename(url):
    """Extract a safe filename from URL."""
    parsed = urlparse(url)
    name = os.path.basename(parsed.path)

    # Decode URL encoding
    name = unquote(name)

    # If empty, fallback
    if not name:
        name = "file.pdf"

    # Ensure .pdf extension
    if not name.lower().endswith(".pdf"):
        name += ".pdf"

    # Clean illegal characters
    name = sanitize_filename(name)

    return name

def download_pdf(url, save_path):
    """Download a PDF with error handling."""
    try:
        response = requests.get(url, timeout=20)
        if response.status_code == 200 and "pdf" in response.headers.get("Content-Type", "").lower():
            with open(save_path, "wb") as f:
                f.write(response.content)
            print(f"Downloaded: {save_path}")
            return True
        else:
            print(f"Skipping (Not a PDF or bad response): {url}")
            return False
    except RequestException as e:
        print(f"Error downloading {url}: {e}")
        return False

def main():
    csv_path = input("Enter the CSV file path: ").strip()
    output_root = input("Enter the output folder path: ").strip()

    if not os.path.exists(output_root):
        os.makedirs(output_root)

    failed_links = []  # store undownloadable links

    with open(csv_path, "r", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            sector = row.get("Sector")
            link = row.get("Link")

            if not sector or not link:
                print("Skipping row (missing data):", row)
                continue

            # Create sector folder safely
            safe_sector = sanitize_filename(sector)
            sector_folder = os.path.join(output_root, safe_sector)
            os.makedirs(sector_folder, exist_ok=True)

            filename = safe_filename(link)
            save_path = os.path.join(sector_folder, filename)

            success = download_pdf(link, save_path)
            if not success:
                failed_links.append({"Sector": sector, "Link": link})

    # Write failed links CSV
    other_links_path = os.path.join(output_root, "other_links.csv")
    with open(other_links_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["Sector", "Link"])
        writer.writeheader()
        writer.writerows(failed_links)

    print("\nCompleted downloading all PDFs.")
    print(f"Undownloadable links saved to: {other_links_path}")

if __name__ == "__main__":
    main()
