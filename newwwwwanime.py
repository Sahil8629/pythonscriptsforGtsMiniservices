import os, csv, shutil, re, requests
from urllib.parse import urlparse, parse_qs

CHUNK_SIZE = 32768

def ensure_dir(path):
    if not os.path.isdir(path):
        os.makedirs(path, exist_ok=True)

def download_stream(url, dest_path, session=None):
    if session is None:
        session = requests.Session()
    headers = {"User-Agent": "Mozilla/5.0"}
    with session.get(url, stream=True, headers=headers) as r:
        r.raise_for_status()
        content_type = r.headers.get("Content-Type", "")
        if "video" in content_type and not dest_path.lower().endswith(".mp4"):
            dest_path += ".mp4"
        with open(dest_path + ".part", "wb") as f:
            for chunk in r.iter_content(CHUNK_SIZE):
                if chunk:
                    f.write(chunk)
        shutil.move(dest_path + ".part", dest_path)
    return dest_path

def download_from_gdrive(file_id, dest_path, session=None):
    if session is None:
        session = requests.Session()
    URL = "https://drive.google.com/uc?export=download"
    with session.get(URL, params={"id": file_id}, stream=True) as r:
        if "text/html" in r.headers.get("Content-Type", ""):
            # try to extract confirm token
            token = re.search(r"confirm=([0-9A-Za-z_-]+)", r.text)
            if token:
                confirm = token.group(1)
                r = session.get(URL, params={"id": file_id, "confirm": confirm}, stream=True)
        return download_stream(r.url, dest_path, session=session)

def smart_download(link, dest_path, session=None):
    parsed = urlparse(link)
    qs = parse_qs(parsed.query)
    if "id" in qs:  # Google Drive ID
        file_id = qs["id"][0]
        print(f"🔑 Found Google Drive ID: {file_id}")
        return download_from_gdrive(file_id, dest_path, session=session)
    return download_stream(link, dest_path, session=session)

def process_csv(csv_path, out_folder):
    ensure_dir(out_folder)
    session = requests.Session()
    with open(csv_path, newline='', encoding='utf-8') as f:
        reader = csv.reader(f)
        first = next(reader, None)
        if first and ("link" in first[0].lower() or "filename" in first[1].lower()):
            pass
        else:
            f.seek(0)
            reader = csv.reader(f)
        for row in reader:
            if len(row) < 2: continue
            link, filename = row[0].strip(), row[1].strip()
            dest_path = os.path.join(out_folder, filename)
            if os.path.exists(dest_path):
                print(f"✅ Already exists: {dest_path}")
                continue
            print(f"⬇️ Downloading {filename} ...")
            try:
                smart_download(link, dest_path, session=session)
                print(f"   ✔ Saved: {dest_path}")
            except Exception as e:
                print(f"   ❌ Failed: {e}")

if __name__ == "__main__":
    csv_path = input("📂 Enter path to CSV file: ").strip('"')
    out_folder = input("📂 Enter output folder path: ").strip('"')
    process_csv(csv_path, out_folder)
