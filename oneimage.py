import os
import shutil

def is_image_file(filename):
    """Check if a file is an image based on extension."""
    image_extensions = ('.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp')
    return filename.lower().endswith(image_extensions)

def move_folders_with_multiple_images(input_dir, output_dir):
    # Ensure output directory exists
    os.makedirs(output_dir, exist_ok=True)

    # Loop through subfolders
    for folder_name in os.listdir(input_dir):
        folder_path = os.path.join(input_dir, folder_name)

        if os.path.isdir(folder_path):
            # Count images inside the folder
            image_count = sum(
                1 for f in os.listdir(folder_path) if is_image_file(f)
            )

            if image_count > 1:
                dest_path = os.path.join(output_dir, folder_name)
                print(f"📂 Moving folder '{folder_name}' ({image_count} images)...")
                shutil.move(folder_path, dest_path)

    print("✅ Done! All folders with multiple images moved.")

if __name__ == "__main__":
    input_dir = input("Enter the path of the main folder (with subfolders): ").strip()
    output_dir = input("Enter the path of the output folder: ").strip()

    move_folders_with_multiple_images(input_dir, output_dir)
