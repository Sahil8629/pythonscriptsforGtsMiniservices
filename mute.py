import os
import subprocess

def mute_videos():
    # Ask for input folder
    input_folder = input("Enter the path of the folder containing videos: ").strip()
    
    if not os.path.isdir(input_folder):
        print("❌ Invalid folder path.")
        return
    
    # Create output folder
    output_folder = os.path.join(os.path.dirname(input_folder), "Muted_Videos")
    os.makedirs(output_folder, exist_ok=True)

    # Process each video file
    for filename in os.listdir(input_folder):
        input_path = os.path.join(input_folder, filename)

        # Skip non-files
        if not os.path.isfile(input_path):
            continue

        # Skip non-video formats (add more if needed)
        if not filename.lower().endswith((".mp4", ".mov", ".mkv", ".avi", ".flv", ".wmv")):
            continue

        output_path = os.path.join(output_folder, filename)

        # FFmpeg command to mute video (remove audio)
        command = [
            "ffmpeg", "-i", input_path,
            "-c", "copy", "-an",  # copy video, remove audio
            output_path, "-y"     # overwrite if exists
        ]

        print(f"🔇 Muting: {filename}")
        subprocess.run(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    print(f"\n✅ All muted videos are saved in: {output_folder}")

if __name__ == "__main__":
    mute_videos()
