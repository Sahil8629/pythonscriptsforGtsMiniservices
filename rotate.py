from PIL import Image
import os

input_folder = input("Enter INPUT folder path: ").strip().strip('"').strip("'")
output_folder = input("Enter OUTPUT folder path: ").strip().strip('"').strip("'")

os.makedirs(output_folder, exist_ok=True)

for file in os.listdir(input_folder):
    if file.lower().endswith((".jpg", ".jpeg", ".png", ".tif", ".tiff")):
        inp = os.path.join(input_folder, file)
        out = os.path.join(output_folder, file)

        img = Image.open(inp)

        # Rotate 90 degrees RIGHT (clockwise)
        rotated = img.rotate(-90, expand=True)

        rotated.save(out)
        print(f"Rotated: {file}")
