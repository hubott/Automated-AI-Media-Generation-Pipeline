import os
import random
import requests
import subprocess
import openai
from dotenv import load_dotenv
import textwrap

# ---------------- Config ----------------
load_dotenv()
openai.api_key = os.getenv("OPEN_AI_KEY")

SUBREDDITS = [
    "HFY",  # Humans Fuck Yeah (goldmine)
    "WritingPrompts",
    "shortstories",
    "scifi",
    "Aliens",
]

import time

timestamp = int(time.time())
AUDIO_FILE = f"audio/final_story_{timestamp}.mp3"
VERTICAL_VIDEO = f"output/vertical_video_{timestamp}.mp4"
SRT_FILE = f"output/subtitles_{timestamp}.srt"
FINAL_VIDEO = f"output/final_video_{timestamp}.mp4"


os.makedirs("audio", exist_ok=True)
os.makedirs("output", exist_ok=True)

# ---------------- Reddit Scraper ----------------
def fetch_posts():
    posts = []
    headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                          "AppleWebKit/537.36 (KHTML, like Gecko) "
                          "Chrome/115.0 Safari/537.36"
        }
    for sub in SUBREDDITS:
        url = f"https://www.reddit.com/r/{sub}/top.json?t=week&limit=20"
        res = requests.get(url, headers=headers)
        if res.status_code != 200:
            continue
        try:
            data = res.json()
        except:
            continue
        for post in data["data"]["children"]:
            p = post["data"]
            if p["ups"] > 600 and len(p["selftext"]) > 400:
                posts.append({
                    "title": p["title"],
                    "text": p["selftext"],
                    "ups": p["ups"],
                    "sub": sub
                })
                print(p["url"])
    return posts

def choose_post(posts):
    for i, p in enumerate(posts):
        print(f"{i}: [{p['sub']}] {p['ups']} upvotes")
        print(p["title"])
        print(len(p["text"]))
        print("-" * 60)
    idx = int(input("\nPick a post number: "))
    return posts[idx]

def clean_text(text):
    text = text.replace("\n", " ")
    text = text.replace("EDIT:", "")
    text = text.replace("TL;DR", "")
    return text.strip()

# ---------------- OpenAI TTS ----------------
def generate_openai_tts(text, output_file=AUDIO_FILE):
    print("🎙 Generating TTS audio...")
    response = openai.audio.speech.create(
        model="gpt-4o-mini-tts",
        voice="fable",
        input=text
    )
    with open(output_file, "wb") as f:
        f.write(response.read())  # .read() gives bytes
    return output_file

# ---------------- Video Processing ----------------
def pick_gameplay_clip():
    clips = [f for f in os.listdir("backgrounds") if f.endswith(".mp4")]
    if not clips:
        raise FileNotFoundError("No gameplay clips found in backgrounds/")
    return os.path.join("backgrounds", random.choice(clips))

def create_vertical_video(gameplay_file, audio_file, output_file=VERTICAL_VIDEO):
    # get audio duration
    result = subprocess.run(
        ["ffprobe", "-i", audio_file, "-show_entries", "format=duration",
         "-v", "quiet", "-of", "csv=p=0"],
        stdout=subprocess.PIPE, text=True
    )
    audio_duration = float(result.stdout.strip())

    # combine video/audio, loop video if shorter
    cmd = [
    "ffmpeg", "-y",
    "-stream_loop", "-1", "-i", gameplay_file,  # loop gameplay video
    "-i", audio_file,                            # TTS audio
    "-t", str(audio_duration),
    "-vf", "scale=1080:1920,setsar=1",
    "-map", "0:v:0",  # video from first input
    "-map", "1:a:0",  # audio from second input
    "-c:v", "libx264",
    "-c:a", "aac",
    "-shortest",
    output_file
]

    subprocess.run(cmd)
    print(f"📽 Video saved to {output_file}")

# ---------------- Captions Generation ----------------
def format_time(seconds):
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    ms = int((seconds - int(seconds)) * 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

def generate_captions_whisper(audio_file, srt_file=SRT_FILE, wrap_width=30, min_line_duration=1.0):
    """
    Transcribe audio with Whisper and generate readable, consecutive SRT captions.
    """
    os.makedirs(os.path.dirname(srt_file), exist_ok=True)
    
    print("🎙 Transcribing audio with Whisper...")
    with open(audio_file, "rb") as f:
        transcript = openai.audio.transcriptions.create(
            file=f,
            model="whisper-1",
            response_format="verbose_json"
        )

    # Get segments; fallback if segments missing
    segments = getattr(transcript, "segments", None)
    if not segments:
        segments = [{"start": 0.0, "end": None, "text": transcript.text}]

    print("📝 Creating SRT...")
    srt_index = 1
    with open(srt_file, "w") as f:
        for seg in segments:
            start = seg.start
            text = seg.text.strip()
            words = text.split()
            end = seg.end if seg.end is not None else start + 5 # estimate 0.5s per word if no end time

            
            wrapped_lines = textwrap.wrap(text, width=wrap_width)

            # Split duration across lines
            duration_per_line = max((end - start) / len(wrapped_lines), min_line_duration)
            line_start = start

            for line in wrapped_lines:
                line_end = line_start + duration_per_line
                f.write(f"{srt_index}\n{format_time(line_start)} --> {format_time(line_end)}\n{line}\n\n")
                srt_index += 1
                line_start = line_end

    print(f"✅ SRT saved to {srt_file}")
    return srt_file

def burn_captions(input_video, srt_file, final_output=FINAL_VIDEO):
    cmd = [
        "ffmpeg", "-y",
        "-i", input_video,
        "-vf", f"subtitles={srt_file}:force_style='FontName=Arial,Fontsize=28,Outline=2,Shadow=1,Alignment=2,MarginV=100'",
        final_output
    ]
    subprocess.run(cmd)
    print(f"✅ Final video with captions saved to {final_output}")

# ---------------- Main Pipeline ----------------
if __name__ == "__main__":
    posts = fetch_posts()
    if not posts:
        print("No posts found. Exiting.")
        exit()

    post = choose_post(posts)
    script = f"{post['title']}. {clean_text(post['text'])}"

    # 1️⃣ Generate TTS audio
    tts_file = generate_openai_tts(script)

    # 2️⃣ Pick gameplay clip and combine
    gameplay_file = pick_gameplay_clip()
    create_vertical_video(gameplay_file, tts_file)

    # 3️⃣ Generate Whisper captions
    srt_file = generate_captions_whisper(tts_file)

    # 4️⃣ Burn captions onto video
    burn_captions(VERTICAL_VIDEO, srt_file)

    print("🎉 All done! Check the output folder for your final video.")
