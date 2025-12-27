import os
import subprocess

# 👇 Your Poppler bin path
POPPLER_PATH = r"C:\Users\GTS\Downloads\Release-25.07.0-0\poppler-25.07.0\Library\bin"

def pdf_to_jpg_fast(input_folder, output_folder):
    os.makedirs(output_folder, exist_ok=True)

    for filename in os.listdir(input_folder):
        if filename.lower().endswith(".pdf"):
            pdf_path = os.path.join(input_folder, filename)
            pdf_name = os.path.splitext(filename)[0]

            pdf_output_folder = os.path.join(output_folder, pdf_name)
            os.makedirs(pdf_output_folder, exist_ok=True)

            print(f"Converting {filename} ...")

            try:
                # ✅ Call pdftoppm directly (much faster)
                output_pattern = os.path.join(pdf_output_folder, f"{pdf_name}_page")
                cmd = [
                    os.path.join(POPPLER_PATH, "pdftoppm.exe"),
                    "-jpeg",               # output format
                    "-r", "150",           # DPI (use 150 for speed, 300 for HQ)
                    pdf_path,
                    output_pattern
                ]
                subprocess.run(cmd, check=True)
                print(f"✅ Converted {filename} to JPG in {pdf_output_folder}")
            except Exception as e:
                print(f"❌ Failed to process {filename}: {e}")

def main():
    input_folder = input("Enter the path of the folder containing PDFs: ").strip()
    output_folder = input("Enter the path of the output folder: ").strip()

    pdf_to_jpg_fast(input_folder, output_folder)

if __name__ == "__main__":
    main()
