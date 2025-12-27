import os
import shutil
from langdetect import detect
from PyPDF2 import PdfReader

def extract_text_from_pdf(pdf_path):
    """Extract text from a PDF using PyPDF2."""
    try:
        reader = PdfReader(pdf_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
        return text.strip()
    except Exception as e:
        print(f"⚠️ Could not read {os.path.basename(pdf_path)}: {e}")
        return ""

def detect_language(text):
    """Detect the language of given text."""
    try:
        if len(text.strip()) < 20:
            return "unknown"  # too little text
        return detect(text)
    except Exception:
        return "unknown"

def main():
    print("\n📘 Hindi PDF Detector & Sorter")
    source_folder = input("📂 Enter folder path containing PDFs: ").strip()
    hindi_folder = os.path.join(source_folder, "hindi")

    os.makedirs(hindi_folder, exist_ok=True)

    pdf_files = [f for f in os.listdir(source_folder) if f.lower().endswith(".pdf")]
    if not pdf_files:
        print("⚠️ No PDF files found in the folder.")
        return

    print(f"🔍 Checking {len(pdf_files)} PDF files...\n")

    hindi_count = 0

    for pdf_name in pdf_files:
        pdf_path = os.path.join(source_folder, pdf_name)
        text = extract_text_from_pdf(pdf_path)
        lang = detect_language(text)
        if lang == "hi":  # Hindi detected
            hindi_count += 1
            dest_path = os.path.join(hindi_folder, pdf_name)
            shutil.move(pdf_path, dest_path)
            print(f"✅ Moved Hindi PDF: {pdf_name}")
        else:
            print(f"➡️ Skipped (Language: {lang}): {pdf_name}")

    print("\n📦 Completed!")
    print(f"✅ Total Hindi PDFs moved: {hindi_count}")
    print(f"📁 Hindi PDFs saved in: {hindi_folder}")

if __name__ == "__main__":
    main()
