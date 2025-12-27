import os
from pdf2image import convert_from_path
import pytesseract
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from PIL import Image

# Optional: set this if tesseract is not in PATH (Windows only)
# pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def convert_pdf_to_fillable(pdf_path, output_path="output_fillable.pdf"):
    # Step 1: Convert PDF pages to images
    print("📄 Converting PDF pages to images...")
    images = convert_from_path(pdf_path, dpi=200)

    # Step 2: Create a canvas for output PDF
    c = canvas.Canvas(output_path, pagesize=letter)

    for page_index, img in enumerate(images):
        print(f"🔍 Processing page {page_index + 1}...")

        # Step 3: Run OCR on the image
        ocr_data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)

        # Step 4: Place form fields based on keywords
        for i, word in enumerate(ocr_data["text"]):
            word_lower = word.lower()
            if word_lower in ["name", "date", "email", "phone", "address"]:
                x = ocr_data["left"][i]
                y = 792 - ocr_data["top"][i]  # Flip Y-axis for PDF
                w = 200
                h = 20

                field_name = f"field_{page_index}_{i}"

                # Draw label and add a text field
                c.drawString(x, y + 5, word + ":")
                c.acroForm.textfield(
                    name=field_name,
                    tooltip=word,
                    x=x + 50,
                    y=y,
                    width=w,
                    height=h,
                    borderStyle="inset",
                    borderWidth=1,
                    forceBorder=True,
                )

        c.showPage()

    c.save()
    print(f"✅ Done! Fillable PDF saved as: {output_path}")


# === Main ===
if __name__ == "__main__":
    input_pdf = input("📥 Enter the path to your scanned or flat PDF: ").strip().strip('"')

    if not os.path.exists(input_pdf):
        print("❌ File not found. Please check the path.")
    else:
        convert_pdf_to_fillable(input_pdf)
