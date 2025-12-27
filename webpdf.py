import requests
from bs4 import BeautifulSoup
import os
from urllib.parse import urljoin

def download_pdfs():
    # Ask for inputs
    url = input("Enter website URL: ").strip()
    folder = input("Enter folder path to save PDFs: ").strip()

    # Create folder if not exists
    os.makedirs(folder, exist_ok=True)

    print("\nFetching website...")

    # Fetch webpage
    response = requests.get(url)
    if response.status_code != 200:
        print("Error fetching website.")
        return

    soup = BeautifulSoup(response.text, "html.parser")

    # Find all PDF links
    links = soup.find_all("a", href=True)
    pdf_links = []

    for link in links:
        href = link["href"]
        if href.lower().endswith(".pdf"):
            full_url = urljoin(url, href)
            pdf_links.append(full_url)

    if not pdf_links:
        print("No PDF files found.")
        return

    print(f"\nFound {len(pdf_links)} PDF files. Downloading...\n")

    # Download each PDF
    for pdf_url in pdf_links:
        filename = pdf_url.split("/")[-1]
        filepath = os.path.join(folder, filename)

        try:
            pdf_data = requests.get(pdf_url)
            with open(filepath, "wb") as f:
                f.write(pdf_data.content)

            print(f"Downloaded: {filename}")

        except Exception as e:
            print(f"Failed to download {pdf_url}: {e}")

    print("\nAll done!")

# Run program
if __name__ == "__main__":
    download_pdfs()
