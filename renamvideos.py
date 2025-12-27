import os

# Ask user for folder path
folder_path = input("Enter the folder path containing your videos: ").strip()

# Check if folder exists
if not os.path.isdir(folder_path):
    print("❌ The folder path you entered does not exist.")
else:
    # List all files in the folder
    for filename in os.listdir(folder_path):
        # Check if the file is a video (common video extensions)
        if filename.lower().endswith(('.mp4', '.mov', '.avi', '.mkv', '.flv', '.wmv')):
            new_name = filename.replace('_', ' ')
            old_file = os.path.join(folder_path, filename)
            new_file = os.path.join(folder_path, new_name)

            # Rename only if name changes
            if old_file != new_file:
                os.rename(old_file, new_file)
                print(f'Renamed: "{filename}" --> "{new_name}"')

    print("✅ Renaming complete!")
