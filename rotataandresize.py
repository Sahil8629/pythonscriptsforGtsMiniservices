from PIL import Image
import os
import sys

def clean_path(p):
    # Removes accidental quotes from Windows copy-paste
    return p.strip().strip('"').strip("'")


def get_print_info(perfect_image_path):
    try:
        img = Image.open(perfect_image_path)
    except Exception as e:
        print("❌ Cannot open perfect image:", e)
        sys.exit(1)

    # Read DPI (fallback if missing)
    dpi_x, dpi_y = img.info.get("dpi", (300, 300))

    # Calculate print size in inches
    px_w, px_h = img.size
    width_in = px_w / dpi_x
    height_in = px_h / dpi_y

    return width_in, height_in, dpi_x, dpi_y


def process_folder(input_folder, output_folder, perfect_image):
    if not os.path.isdir(input_folder):
        print("❌ Input folder not found")
        sys.exit(1)

    os.makedirs(output_folder, exist_ok=True)

    width_in, height_in, dpi_x, dpi_y = get_print_info(perfect_image)

    print("\n📐 Reference (perfect) print size:")
    print(f"   {width_in:.2f} × {height_in:.2f} inches @ {dpi_x} DPI\n")

    target_px_w = int(width_in * dpi_x)
    target_px_h = int(height_in * dpi_y)

    for file in os.listdir(input_folder):
        if file.lower().endswith((".jpg", ".jpeg", ".png", ".tif", ".tiff")):
            inp = os.path.join(input_folder, file)
            out = os.path.join(output_folder, file)

            try:
                img = Image.open(inp)

                # 🔄 Rotate 90° RIGHT (clockwise)
                img = img.rotate(-90, expand=True)

                # 📐 Resize to match print size
                resized = img.resize(
                    (target_px_w, target_px_h),
                    Image.LANCZOS
                )

                # 💾 Save with DPI
                resized.save(out, dpi=(dpi_x, dpi_y))
                print(f"✔ Rotated + resized: {file}")

            except Exception as e:
                print(f"❌ Failed {file}: {e}")

    print("\n✅ All images rotated and print-size matched.")


if __name__ == "__main__":
    input_folder = clean_path(input("Enter INPUT folder path: "))
    output_folder = clean_path(input("Enter OUTPUT folder path: "))
    perfect_image = clean_path(input("Enter PERFECT image path: "))

    process_folder(input_folder, output_folder, perfect_image)
