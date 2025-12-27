import os
from PIL import Image

# ===== SETTINGS =====
GAP_HEIGHT = 40              # gap height in pixels
GAP_COLOR = (255, 255, 255)  # white gap
# ====================

def combine_images_top_bottom(img1_path, img2_path):
    img1 = Image.open(img1_path).convert("RGB")
    img2 = Image.open(img2_path).convert("RGB")

    # Resize images to same width
    w = min(img1.width, img2.width)
    img1 = img1.resize((w, int(img1.height * w / img1.width)))
    img2 = img2.resize((w, int(img2.height * w / img2.width)))

    combined_height = img1.height + GAP_HEIGHT + img2.height

    # Create canvas
    combined_img = Image.new("RGB", (w, combined_height), GAP_COLOR)

    # Paste images
    combined_img.paste(img1, (0, 0))
    combined_img.paste(img2, (0, img1.height + GAP_HEIGHT))

    return combined_img


def main():
    input_dir = input("Enter INPUT folder path: ").strip()
    output_dir = input("Enter OUTPUT folder path: ").strip()

    os.makedirs(output_dir, exist_ok=True)

    images = sorted([
        f for f in os.listdir(input_dir)
        if f.lower().endswith(('.jpg', '.jpeg', '.png'))
    ])

    if len(images) < 2:
        print("❌ Need at least 2 images.")
        return

    count = 1
    for i in range(0, len(images) - 1, 2):
        img1_path = os.path.join(input_dir, images[i])
        img2_path = os.path.join(input_dir, images[i + 1])

        combined_img = combine_images_top_bottom(img1_path, img2_path)

        out_path = os.path.join(output_dir, f"combined_{count:03}.jpg")
        combined_img.save(out_path, quality=95)

        print(f"✔ Saved: {out_path}")
        count += 1

    print("\n✅ Done. Output matches vertical layout!")


if __name__ == "__main__":
    main()
