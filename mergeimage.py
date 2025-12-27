import os
from PIL import Image

def combine_images_side_by_side(img1_path, img2_path):
    img1 = Image.open(img1_path).convert("RGB")
    img2 = Image.open(img2_path).convert("RGB")

    # Resize images to same height
    h = min(img1.height, img2.height)
    img1 = img1.resize((int(img1.width * h / img1.height), h))
    img2 = img2.resize((int(img2.width * h / img2.height), h))

    # Create new image
    combined_width = img1.width + img2.width
    combined_img = Image.new("RGB", (combined_width, h), (255, 255, 255))

    combined_img.paste(img1, (0, 0))
    combined_img.paste(img2, (img1.width, 0))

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
        print("❌ Need at least 2 images to combine.")
        return

    count = 1
    for i in range(0, len(images) - 1, 2):
        img1_path = os.path.join(input_dir, images[i])
        img2_path = os.path.join(input_dir, images[i + 1])

        combined_img = combine_images_side_by_side(img1_path, img2_path)

        output_path = os.path.join(output_dir, f"combined_{count:03}.jpg")
        combined_img.save(output_path, quality=95)
        print(f"✔ Saved: {output_path}")

        count += 1

    print("\n✅ All images processed successfully!")


if __name__ == "__main__":
    main()
