import os
import shutil

def rename_images(root_folder, output_folder):
    os.makedirs(output_folder, exist_ok=True)

    counter = 1
    valid_exts = ('.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff', '.webp')

    for folder in sorted(os.listdir(root_folder)):
        folder_path = os.path.join(root_folder, folder)
        if not os.path.isdir(folder_path):
            continue

        for file in sorted(os.listdir(folder_path)):
            if file.lower().endswith(valid_exts):
                old_path = os.path.join(folder_path, file)

                ext = os.path.splitext(file)[1].lower()
                new_filename = f"{counter}{ext}"
                new_path = os.path.join(output_folder, new_filename)

                shutil.copy2(old_path, new_path)  # copy instead of move

                print(f"✔ {old_path} → {new_path}")
                counter += 1

    print(f"\n✅ Done! Total {counter-1} images renamed and copied.")

# ==== ASK USER FOR INPUT ====
if __name__ == "__main__":
    root_folder = input("Enter the path of the main folder (containing 320 folders): ").strip('"')
    output_folder = input("Enter the path of the output folder (renamed images will be saved here): ").strip('"')

    rename_images(root_folder, output_folder)
