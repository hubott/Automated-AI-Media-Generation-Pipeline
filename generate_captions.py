import os
import subprocess
import openai
from dotenv import load_dotenv
import textwrap

load_dotenv()
openai.api_key = os.getenv("OPEN_AI_KEY")

# ---------------- Paths ----------------
AUDIO_FILE = "audio/final_story.mp3"           # your TTS audio
VIDEO_FILE = "output/vertical_video.mp4"      # your video (TTS + gameplay)
SRT_FILE = "output/subtitles.srt"
FINAL_VIDEO = "output/final_video.mp4"
SCRIPT = "output/script.txt"

os.makedirs("output", exist_ok=True)

# ---------------- Captions Generation ----------------
def format_time(seconds):
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    ms = int((seconds - int(seconds)) * 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

def generate_captions_whisper(audio_file, srt_file=SRT_FILE):
    print("🎙 Transcribing audio with Whisper...")
    with open(audio_file, "rb") as f:
        transcript = openai.audio.transcriptions.create(
            file=f,
            model="whisper-1",
            response_format="verbose_json"  # returns segments with timestamps
        )

    # Extract segments
    segments = getattr(transcript, "segments", None)
    if not segments:
        # fallback: single block for entire audio
        segments = [{"start": 0.0, "end": None, "text": transcript.text}]

    # Generate readable SRT
    print("📝 Creating SRT...")
    with open(srt_file, "w") as f:
        srt_index = 1
        for seg in segments:
            start = seg.start
            end = seg.end if seg.end is not None else start + 5.0
            wrapped = textwrap.wrap(seg.text.strip(), width=40)
            for line in wrapped:
                f.write(f"{srt_index}\n{format_time(start)} --> {format_time(end)}\n{line}\n\n")
                srt_index += 1

    print(f"✅ SRT saved to {srt_file}")
    return srt_file

def burn_captions(input_video, srt_file, final_output=FINAL_VIDEO):
    cmd = [
        "ffmpeg", "-y",
        "-i", input_video,
        "-vf", f"subtitles={srt_file}:force_style='FontName=Arial,Fontsize=36,Outline=2,Shadow=1,Alignment=2'",
        final_output
    ]
    subprocess.run(cmd)
    print(f"✅ Final video with captions saved to {final_output}")

# ---------------- Main Pipeline ----------------
if __name__ == "__main__":
    script = SCRIPT
    tts_file = AUDIO_FILE  # Assume TTS audio is already generated and saved to AUDIO_FILE
    vertical_video = VIDEO_FILE  # Assume vertical video is already generated and saved to VIDEO_FILE


    # 3️⃣ Generate Whisper captions
    srt_file = generate_captions_whisper(tts_file)

    # 4️⃣ Burn captions onto video
    burn_captions(VIDEO_FILE, srt_file)

    print("🎉 All done! Check the output folder for your final video.")