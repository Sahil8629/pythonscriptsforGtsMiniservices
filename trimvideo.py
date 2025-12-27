import os
from moviepy import editor
VideoFileClip = editor.VideoFileClip


def trim_videos(input_folder, output_folder):
    # ✅ Ensure output folder exists
    os.makedirs(output_folder, exist_ok=True)

    # ✅ Loop through all files in input folder
    for filename in os.listdir(input_folder):
        if filename.lower().endswith(('.mp4', '.mov', '.avi', '.mkv', '.flv')):
            input_path = os.path.join(input_folder, filename)
            output_path = os.path.join(output_folder, filename)

            try:
                clip = VideoFileClip(input_path)
                duration = clip.duration

                # Start trimming from 3 sec
                start_time = 3

                if duration >= 7:
                    end_time = min(start_time + 7, duration)
                else:
                    end_time = min(start_time + 5, duration)

                if start_time < duration:
                    trimmed = clip.subclip(start_time, end_time)
                    trimmed.write_videofile(output_path, codec="libx264", audio_codec="aac")
                    print(f"✅ Trimmed {filename} and saved to {output_path}")
                else:
                    print(f"⚠️ Skipped {filename}: video shorter than 3 seconds")

                clip.close()

            except Exception as e:
                print(f"❌ Error processing {filename}: {e}")


if __name__ == "__main__":
    input_folder = input("Enter input folder path: ").strip()
    output_folder = input("Enter output folder path: ").strip()
    trim_videos(input_folder, output_folder)
