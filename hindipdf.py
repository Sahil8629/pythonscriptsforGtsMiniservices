import requests
from bs4 import BeautifulSoup
import os
import csv

def ensure_unique_filename(folder, filename):
    """Return a unique filename (no overwriting)."""
    base, ext = os.path.splitext(filename)
    counter = 1
    unique_name = filename
    while os.path.exists(os.path.join(folder, unique_name)):
        unique_name = f"{base}_{counter}{ext}"
        counter += 1
    return unique_name

def download_pdf(url, folder_path):
    """Download a single PDF file safely."""
    filename = os.path.basename(url)
    filename = ensure_unique_filename(folder_path, filename)
    local_path = os.path.join(folder_path, filename)

    try:
        response = requests.get(url, stream=True, timeout=20)
        response.raise_for_status()
        with open(local_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        print(f"✅ Downloaded: {filename}")
        return True
    except Exception as e:
        print(f"❌ Failed to download {url}: {e}")
        return False

def extract_pdf_links(website_url):
    """Extract all PDF links from a website."""
    try:
        response = requests.get(website_url, timeout=20)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')

        pdf_links = []
        for link in soup.find_all('a', href=True):
            href = link['href']
            if href.lower().endswith('.pdf'):
                full_url = requests.compat.urljoin(website_url, href)
                pdf_links.append(full_url)

        return pdf_links
    except Exception as e:
        print(f"❌ Error fetching website: {e}")
        return []

def main():
    print("\n📥 PDF Extractor & Downloader (Safe Version)")
    website_url = input("🌐 Enter website URL: ").strip()
    csv_path = input("📄 Enter path to save CSV file (e.g., C:\\Users\\You\\Documents\\pdf_links.csv): ").strip()
    download_folder = input("📁 Enter folder path to save PDFs: ").strip()

    # Ensure folders exist
    os.makedirs(os.path.dirname(csv_path), exist_ok=True)
    os.makedirs(download_folder, exist_ok=True)

    # Extract links
    pdf_links = extract_pdf_links(website_url)
    if not pdf_links:
        print("⚠️ No PDF links found on the page.")
        return

    print(f"\n🔗 Found {len(pdf_links)} PDF links. Starting downloads...\n")

    # Write links to CSV
    try:
        with open(csv_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(['PDF_URL'])
            for pdf_url in pdf_links:
                writer.writerow([pdf_url])
                download_pdf(pdf_url, download_folder)
    except Exception as e:
        print(f"❌ Error writing to CSV: {e}")
        return

    print("\n✅ All done!")
    print(f"📄 Links saved to: {csv_path}")
    print(f"📂 PDFs saved in: {download_folder}")

if __name__ == "__main__":
    main()
