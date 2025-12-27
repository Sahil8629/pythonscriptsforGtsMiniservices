import os
import pandas as pd
import yt_dlp
import re
import subprocess

def sanitize_filename(name):
    """Remove or replace invalid Windows filename characters."""
    return re.sub(r'[<>:"/\\|?*]', "_", str(name))

def list_formats(url):
    """Run yt-dlp -F to list available formats for a URL."""
    try:
        print(f"\n📋 Listing available formats for: {url}\n")
        result = subprocess.run(
            ["yt-dlp", "-F", url],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore"
        )
        print(result.stdout)
    except Exception as e:
        print(f"⚠️ Could not list formats: {e}")

def download_instagram_videos(csv_file, output_base="Instagram_Downloads"):
    """Download videos from CSV into Category/Subcategory folders."""

    os.makedirs(output_base, exist_ok=True)

    # ✅ Read CSV with encoding handling
    try:
        df = pd.read_csv(csv_file, encoding="utf-8")
    except UnicodeDecodeError:
        print("⚠️ UTF-8 failed, trying latin1 encoding...")
        try:
            df = pd.read_csv(csv_file, encoding="latin1")
        except Exception as e:
            print(f"❌ Error reading CSV: {e}")
            return

    required_cols = {"Image Link", "Code", "Category", "Subcategory"}
    if not required_cols.issubset(df.columns):
        print(f"❌ CSV must have columns: {required_cols}")
        return

    for idx, row in df.iterrows():
        video_name = str(row["Code"]).strip()
        url = str(row["Image Link"]).strip()
        category = sanitize_filename(row["Category"]) if not pd.isna(row["Category"]) else "Uncategorized"
        subcategory = sanitize_filename(row["Subcategory"]) if not pd.isna(row["Subcategory"]) else "General"

        if pd.isna(url) or url == "":
            continue

        safe_video_name = sanitize_filename(video_name)
        folder_path = os.path.join(output_base, category, subcategory)
        os.makedirs(folder_path, exist_ok=True)

        output_path = os.path.join(folder_path, f"{safe_video_name}.mp4")

        ydl_opts = {
            "outtmpl": output_path,
            "format": "bv*+ba/b",   # Best video+audio, fallback best
            "merge_output_format": "mp4"
        }

        try:
            print(f"\n🔽 Downloading {url} -> {output_path}")
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
        except Exception as e:
            print(f"❌ Failed to download {url}: {e}")
            # 🆘 If fail, list available formats
            list_formats(url)

if __name__ == "__main__":
    csv_file = input("📂 Enter the full path of the CSV file: ").strip('"').strip()
    output_base = input("📁 Enter the output folder path: ").strip('"').strip()

    if not os.path.exists(csv_file):
        print(f"❌ File '{csv_file}' not found.")
    else:
        download_instagram_videos(csv_file, output_base)
        print("\n✅ All downloads completed!")

      
