import os
import subprocess

def get_video_duration(file_path):
    try:
        # Run ffprobe command to get video duration in seconds
        result = subprocess.run(
            [
                "ffprobe", "-v", "error", "-show_entries",
                "format=duration", "-of",
                "default=noprint_wrappers=1:nokey=1", file_path
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        return float(result.stdout.strip())
    except Exception as e:
        print(f"❌ Could not read {file_path} ({e})")
        return None

def check_short_videos(folder_path, max_duration=5):
    video_extensions = (".mp4", ".mov", ".avi", ".mkv", ".flv", ".wmv")
    short_videos = []

    print(f"\n📂 Scanning folder: {folder_path}\n")

    for filename in os.listdir(folder_path):
        if filename.lower().endswith(video_extensions):
            file_path = os.path.join(folder_path, filename)
            duration = get_video_duration(file_path)

            if duration is not None and duration < max_duration:
                short_videos.append((filename, round(duration, 2)))

    # Print results
    if short_videos:
        print("\n📌 Videos shorter than 5 seconds:\n")
        for video, length in short_videos:
            print(f"- {video} ({length} sec)")
    else:
        print("\n✅ No videos shorter than 5 seconds found.")

if __name__ == "__main__":
    folder = input("Enter the folder path: ").strip('"')
    if os.path.isdir(folder):
        check_short_videos(folder)
    else:
        print("❌ Invalid folder path")
