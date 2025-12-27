import os
import pandas as pd
import yt_dlp
import re

def sanitize_filename(name):
    """Remove or replace invalid Windows filename characters."""
    return re.sub(r'[<>:"/\\|?*]', "_", str(name))

def download_instagram_videos(csv_file, output_base="Instagram_Downloads"):
    """Download Instagram videos from CSV into Category/Subcategory folders."""

    # ✅ Ensure base folder exists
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

    # ✅ Check required columns
    required_cols = {"Image Link", "Code", "Category", "Subcategory"}
    if not required_cols.issubset(df.columns):
        print(f"❌ CSV must have columns: {required_cols}")
        return

    # ✅ Process each row
    for idx, row in df.iterrows():
        video_name = str(row["Code"]).strip()
        url = str(row["Image Link"]).strip()
        category = sanitize_filename(row["Category"]) if not pd.isna(row["Category"]) else "Uncategorized"
        subcategory = sanitize_filename(row["Subcategory"]) if not pd.isna(row["Subcategory"]) else "General"

        if pd.isna(url) or url == "":
            continue

        # ✨ Clean filename
        safe_video_name = sanitize_filename(video_name)

        # 🎯 Create folder structure: Category/Subcategory
        folder_path = os.path.join(output_base, category, subcategory)
        os.makedirs(folder_path, exist_ok=True)

        # 🎯 Output path
        output_path = os.path.join(folder_path, f"{safe_video_name}.mp4")

        ydl_opts = {
            "outtmpl": output_path,
            "format": "mp4/best"
        }

        try:
            print(f"\n🔽 Downloading {url} -> {output_path}")
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
        except Exception as e:
            print(f"❌ Failed to download {url}: {e}")

if __name__ == "__main__":
    # ✅ Ask user for inputs
    csv_file = input("📂 Enter the full path of the CSV file: ").strip('"').strip()
    output_base = input("📁 Enter the output folder path: ").strip('"').strip()

    if not os.path.exists(csv_file):
        print(f"❌ File '{csv_file}' not found.")
    else:
        download_instagram_videos(csv_file, output_base)
        print("\n✅ All downloads completed!")
