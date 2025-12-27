import os

def count_images_in_folder():
    # Ask user for the folder path
    folder_path = input("Enter the path of the folder: ").strip()

    if not os.path.isdir(folder_path):
        print("❌ Invalid folder path. Please try again.")
        return

    # Supported image extensions
    image_extensions = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff", ".webp"}

    count = 0
    for root, _, files in os.walk(folder_path):  # also checks subfolders
        for file in files:
            if os.path.splitext(file)[1].lower() in image_extensions:
                count += 1

    print(f"✅ Total images found in '{folder_path}': {count}")

if __name__ == "__main__":
    count_images_in_folder()
