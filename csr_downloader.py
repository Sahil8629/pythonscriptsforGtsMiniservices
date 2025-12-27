#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Pure-Python CSR PDF Collector + Downloader
------------------------------------------

✔ Uses only Python standard libraries
✔ Python 3.12 compatible
✔ Crawls seed URLs
✔ Extracts direct PDF links
✔ Downloads each PDF to a folder
✔ Creates csv for dataset

Usage:
    python csr_downloader.py --target 150 --folder downloads --csv pdf_list.csv
"""

import re
import os
import csv
import time
import argparse
from urllib.parse import urljoin, urldefrag, urlparse
from urllib.request import Request, urlopen
from html.parser import HTMLParser

# ------------------------------
#   HTML Link Parser
# ------------------------------
class LinkExtractor(HTMLParser):
    def __init__(self, base_url):
        super().__init__()
        self.links = []
        self.base_url = base_url

    def handle_starttag(self, tag, attrs):
        if tag.lower() == "a":
            href = None
            for k, v in attrs:
                if k.lower() == "href":
                    href = v
            if href:
                self.links.append(urljoin(self.base_url, href))


# ------------------------------
#   Heuristics
# ------------------------------
PDF_REGEX = re.compile(r"\.pdf($|\?)", re.I)
YEAR_REGEX = re.compile(r"(20(1[6-9]|2[0-9]|30))")

CSR_TERMS = [
    "nachhalt", "csr", "esg", "dnk",
    "verantwort", "umwelt", "klima",
    "report", "bericht", "geschaefts", "geschäfts"
]


# ------------------------------
#   Fetch Webpage
# ------------------------------
def fetch(url):
    try:
        req = Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urlopen(req, timeout=25) as r:
            return r.read().decode("utf-8", errors="ignore")
    except:
        return None


# ------------------------------
#   Extract PDF Links
# ------------------------------
def extract_pdfs(base_url, html):
    parser = LinkExtractor(base_url)
    parser.feed(html)

    pdfs = []

    for link in parser.links:
        clean = urldefrag(link)[0]

        if not PDF_REGEX.search(clean):
            continue

        lower = clean.lower()

        if not any(t in lower for t in CSR_TERMS):
            continue

        if not YEAR_REGEX.search(lower):
            continue

        pdfs.append(clean)

    return pdfs


# ------------------------------
#   Download File
# ------------------------------
def download_pdf(url, folder):
    try:
        filename = os.path.basename(urlparse(url).path)
        if not filename.lower().endswith(".pdf"):
            filename += ".pdf"

        full_path = os.path.join(folder, filename)

        req = Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urlopen(req, timeout=40) as r:
            with open(full_path, "wb") as f:
                while True:
                    chunk = r.read(4096)
                    if not chunk:
                        break
                    f.write(chunk)

        print(f"✅ Downloaded: {filename}")
        return filename
    except Exception as e:
        print(f"❌ Failed: {url} ({e})")
        return None


# ------------------------------
#   Crawl Pages
# ------------------------------
def crawl(seed_urls, target, delay=0.2):
    seen = set()
    pdf_urls = set()
    queue = list(seed_urls)

    while queue and len(pdf_urls) < target:
        url = queue.pop(0)

        if url in seen:
            continue
        seen.add(url)

        html = fetch(url)
        if not html:
            continue

        # Extract PDF links
        for pdf in extract_pdfs(url, html):
            pdf_urls.add(pdf)
            if len(pdf_urls) >= target:
                break

        # Extract more pages within same domain
        parser = LinkExtractor(url)
        parser.feed(html)

        for link in parser.links:
            if link not in seen and urlparse(link).netloc == urlparse(url).netloc:
                if any(key in link.lower() for key in ["bericht", "report", "nachhalt", "csr", "esg"]):
                    queue.append(link)

        time.sleep(delay)

    return list(pdf_urls)


# ------------------------------
#   Seed URLs
# ------------------------------
SEEDS = [
    "https://www.bayer.com/de/nachhaltigkeit/nachhaltigkeitsberichte",
    "https://www.basf.com/de/de/who-we-are/sustainability/reporting.html",
    "https://www.siemens.com/de/de/nachhaltigkeit/publikationen.html",
    "https://www.henkel.de/nachhaltigkeit/berichte",
    "https://group.mercedes-benz.com/nachhaltigkeit/berichte/",
    "https://www.bmwgroup.com/de/nachhaltigkeit/berichtswesen.html",
    "https://www.dpdhl.com/de/nachhaltigkeit/berichte.html",
    "https://unternehmen.rossmann.de/nachhaltigkeitsbericht/",
    "https://unternehmen.lidl.de/verantwortung/nachhaltigkeitsberichte",
    "https://www.heidelbergmaterials.com/de/geschaeftsberichte",
]


# ------------------------------
#   Main
# ------------------------------
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", type=int, default=150)
    parser.add_argument("--folder", type=str, default="downloads")
    parser.add_argument("--csv", type=str, default="pdf_list.csv")
    args = parser.parse_args()

    os.makedirs(args.folder, exist_ok=True)

    print("\n🔍 Collecting PDF links...\n")
    pdf_links = crawl(SEEDS, args.target)

    print(f"\n✅ Found {len(pdf_links)} PDF links")
    print(f"📥 Downloading PDFs into folder: {args.folder}\n")

    saved_files = []

    for pdf_url in pdf_links:
        file = download_pdf(pdf_url, args.folder)
        if file:
            saved_files.append((file, pdf_url))

    # Write CSV
    with open(args.csv, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["filename", "pdf_url"])
        w.writerows(saved_files)

    print(f"\n✅ Completed!")
    print(f"📄 CSV saved: {args.csv}")
    print(f"📂 PDFs saved in: {args.folder}\n")


if __name__ == "__main__":
    main()
