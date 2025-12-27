import os
import csv
import requests

def download_pdfs(csv_path, download_folder):
    # Create the download folder if it doesn't exist
    os.makedirs(download_folder, exist_ok=True)

    with open(csv_path, newline='', encoding='utf-8') as csvfile:
        reader = csv.reader(csvfile)
        for i, row in enumerate(reader, start=1):
            if not row:
                continue
            url = row[0].strip()
            if not url.startswith("http"):
                print(f"[{i}] Skipped invalid URL: {url}")
                continue

            try:
                print(f"[{i}] Downloading: {url}")
                response = requests.get(url, stream=True, timeout=20)
                response.raise_for_status()

                # Extract filename from URL
                filename = os.path.basename(url.split("?")[0])
                if not filename.endswith(".pdf"):
                    filename = f"file_{i}.pdf"

                file_path = os.path.join(download_folder, filename)

                # Save file
                with open(file_path, "wb") as f:
                    for chunk in response.iter_content(1024):
                        f.write(chunk)

                print(f"✅ Saved: {file_path}")

            except Exception as e:
                print(f"❌ Failed to download {url} — {e}")

def main():
    print("=== PDF Downloader ===")
    csv_path = input("Enter CSV file path: ").strip()
    download_folder = input("Enter download folder path: ").strip()

    if not os.path.isfile(csv_path):
        print("❌ CSV file not found!")
        return

    download_pdfs(csv_path, download_folder)
    print("\nAll downloads completed!")

if __name__ == "__main__":
    main()
