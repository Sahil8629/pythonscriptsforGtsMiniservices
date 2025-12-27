import os

def rename_images_sequential():
    folder_path = input("Enter the path of the folder: ").strip()

    if not os.path.isdir(folder_path):
        print("❌ Invalid folder path. Please try again.")
        return

    # Supported image extensions
    image_extensions = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff", ".webp"}

    # Collect all image files
    images = [f for f in os.listdir(folder_path) if os.path.splitext(f)[1].lower() in image_extensions]

    if not images:
        print("❌ No images found in this folder.")
        return

    images.sort()  # to keep order consistent
    for idx, filename in enumerate(images, start=1):
        ext = os.path.splitext(filename)[1].lower()
        new_name = f"{idx}{ext}"
        old_path = os.path.join(folder_path, filename)
        new_path = os.path.join(folder_path, new_name)

        # Avoid overwriting by renaming in two steps if needed
        if old_path != new_path:
            os.rename(old_path, new_path)

    print(f"✅ Renamed {len(images)} images in '{folder_path}'.")

if __name__ == "__main__":
    rename_images_sequential()
