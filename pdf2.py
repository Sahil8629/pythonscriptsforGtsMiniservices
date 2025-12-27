import os
import re
import requests
from bs4 import BeautifulSoup

def download_file(url, folder):
    os.makedirs(folder, exist_ok=True)
    filename = os.path.basename(url.split("?")[0])
    filepath = os.path.join(folder, filename)

    try:
        print(f"Downloading: {url}")
        response = requests.get(url, stream=True, timeout=20)
        response.raise_for_status()
        with open(filepath, "wb") as f:
            for chunk in response.iter_content(1024):
                f.write(chunk)
        print(f"✅ Saved to {filepath}")
    except Exception as e:
        print(f"❌ Failed to download {url} — {e}")

def find_pdfs(page_url, folder):
    print(f"Fetching page: {page_url}")
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(page_url, headers=headers, timeout=20)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    links = []

    for tag in soup.find_all("a", href=True):
        href = tag["href"]
        data_href = tag.get("data-href")

        for link in [href, data_href]:
            if not link:
                continue

            # Clean up relative URLs
            if link.startswith("//"):
                link = "https:" + link
            elif link.startswith("/"):
                base = "/".join(page_url.split("/")[:3])
                link = base + link

            if re.search(r"(CSR|ESG|Sustainability).*\.pdf", link, re.IGNORECASE):
                links.append(link)

    if not links:
        print("⚠️ No matching PDF links found.")
        return

    print(f"Found {len(links)} report(s).")
    for link in links:
        download_file(link, folder)

def main():
    print("=== Sustainability / CSR Report Downloader ===")
    page_url = input("Enter the page URL: ").strip()
    download_folder = input("Enter download folder path: ").strip()

    find_pdfs(page_url, download_folder)

if __name__ == "__main__":
    main()
