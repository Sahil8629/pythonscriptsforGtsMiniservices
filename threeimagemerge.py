import os
from PIL import Image

# ===== SETTINGS =====
GAP_HEIGHT = 10            # gap height (pixels)
GAP_COLOR = (255, 255, 255)  # white gap
IMAGES_PER_PAGE = 3
# ====================

def resize_to_same_width(images):
    min_width = min(img.width for img in images)
    resized = []
    for img in images:
        new_height = int(img.height * min_width / img.width)
        resized.append(img.resize((min_width, new_height)))
    return resized


def combine_three_images(img_paths):
    imgs = [Image.open(p).convert("RGB") for p in img_paths]

    imgs = resize_to_same_width(imgs)

    total_height = sum(img.height for img in imgs) + GAP_HEIGHT * (IMAGES_PER_PAGE - 1)
    width = imgs[0].width

    combined = Image.new("RGB", (width, total_height), GAP_COLOR)

    y_offset = 0
    for img in imgs:
        combined.paste(img, (0, y_offset))
        y_offset += img.height + GAP_HEIGHT

    return combined


def main():
    input_dir = input("Enter INPUT folder path: ").strip()
    output_dir = input("Enter OUTPUT folder path: ").strip()

    os.makedirs(output_dir, exist_ok=True)

    images = sorted([
        f for f in os.listdir(input_dir)
        if f.lower().endswith(('.jpg', '.jpeg', '.png'))
    ])

    if len(images) < 3:
        print("❌ Need at least 3 images.")
        return

    count = 1
    for i in range(0, len(images) - 2, IMAGES_PER_PAGE):
        paths = [os.path.join(input_dir, images[i + j]) for j in range(IMAGES_PER_PAGE)]

        combined = combine_three_images(paths)

        out_path = os.path.join(output_dir, f"combined_{count:03}.jpg")
        combined.save(out_path, quality=95)

        print(f"✔ Saved: {out_path}")
        count += 1

    print("\n✅ Done. 3 images per output created!")


if __name__ == "__main__":
    main()
