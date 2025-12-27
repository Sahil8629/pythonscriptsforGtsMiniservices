import os
from pdf2image import convert_from_path

# 👇 Update this to your Poppler bin path
POPPLER_PATH = r"C:\Users\GTS\Downloads\Release-25.07.0-0\poppler-25.07.0\Library\bin"

def pdf_to_jpg(input_folder, output_folder):
    os.makedirs(output_folder, exist_ok=True)

    for filename in os.listdir(input_folder):
        if filename.lower().endswith(".pdf"):
            pdf_path = os.path.join(input_folder, filename)
            pdf_name = os.path.splitext(filename)[0]

            pdf_output_folder = os.path.join(output_folder, pdf_name)
            os.makedirs(pdf_output_folder, exist_ok=True)

            print(f"Converting {filename} ...")

            try:
                # 👇 Pass Poppler path here
                pages = convert_from_path(pdf_path, dpi=300, poppler_path=POPPLER_PATH)
                for i, page in enumerate(pages):
                    image_path = os.path.join(pdf_output_folder, f"{pdf_name}_page_{i+1}.jpg")
                    page.save(image_path, "JPEG")
                print(f"✅ Saved {len(pages)} pages from {filename} to {pdf_output_folder}")
            except Exception as e:
                print(f"❌ Failed to process {filename}: {e}")

def main():
    input_folder = input("Enter the path of the folder containing PDFs: ").strip()
    output_folder = input("Enter the path of the output folder: ").strip()

    pdf_to_jpg(input_folder, output_folder)

if __name__ == "__main__":
    main()
