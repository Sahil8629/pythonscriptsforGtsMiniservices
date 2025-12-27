import os
import whisper
from pydub import AudioSegment

# Load whisper model
model = whisper.load_model("base")  # You can use "small", "medium", or "large" for more accuracy

# Get input folder from user
folder = input("Enter folder path with audio files: ").strip()

if not os.path.isdir(folder):
    print("❌ Folder not found!")
    exit()

# Convert non-WAV to WAV and transcribe
for file in os.listdir(folder):
    if file.lower().endswith((".mp3", ".wav", ".m4a", ".flac")):
        path = os.path.join(folder, file)
        print(f"\n🎧 Processing: {file}")

        # Convert to WAV format
        audio = AudioSegment.from_file(path)
        wav_path = os.path.join(folder, "temp.wav")
        audio.export(wav_path, format="wav")

        # Run transcription
        result = model.transcribe(wav_path)
        text = result["text"]

        # Save transcript
        output_path = os.path.join(folder, f"{os.path.splitext(file)[0]}_transcript.txt")
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(text)

        print(f"✅ Transcript saved: {output_path}")
        os.remove(wav_path)
