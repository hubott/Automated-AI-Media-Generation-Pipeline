# Automated AI Media Generation Pipeline

An automated pipeline that generates fully captioned videos from text input using AI narration, transcription, and programmatic video assembly.
Built to explore scalable AI-driven media generation using modern APIs and Python-based automation.

## Features

- Generates narrated videos from text content
- Integrates OpenAI for text-to-speech / LLM processing
- Uses Whisper for accurate transcription
- Automatically generates and formats SRT subtitle files
- Synchronises captions with generated audio
- Automates video assembly and editing workflow
- Modular pipeline design for batch or scalable processing

## Tech Stack

**Languages:**
Python

**APIs & AI:**
OpenAI API, Whisper

**Video & Audio Processing:**
FFmpeg, subtitle generation (SRT)

**Other:**
Automation scripting, modular pipeline design

## How It Works

1. Input text content is processed and prepared for narration
2. OpenAI generates voice narration
3. Whisper transcribes audio for precise timing
4. Subtitle files (SRT) are generated and formatted
5. Video, audio, and captions are programmatically combined
6. Final captioned video output is exported

The pipeline is modular, allowing individual components to be reused or extended.

## Project Structure
project-root/     
│  
├─ audio/               # Generated narration files   
├─ backgrounds/         # Background video that is used for video generation   
├─ output/              # Final output for the generated media   
├─ horror.py            # Specifically for generating horror-related media   
├─ scifi.py             # Specifically for generating sci-fi related media     
├─ generate_script.py   # Allows for generation of only the script     
├─ generate_captions.py # Allows for generation and burning of captions onto a video   
├─ requirements.txt     # Contains external libraries used in this project    
└─ main.py              # Main pipeline entry point for general media generation    




## Setup
1. Clone repository     
git clone https://github.com/hubott/Automated-Ai-Media-Generation-Pipeline.git    
cd Automated-Ai-Media-Generation-Pipeline

2. Install dependencies     
pip install -r requirements.txt

3. Add environment variables

Create a .env file:

OPENAI_API_KEY=your_key_here

4. Run pipeline
python main.py

## Example Use Cases
- Automated content generation workflows
- AI-assisted media production
- Captioned video generation pipelines
- Experimentation with LLM + media tooling

## Future Improvements
- Web interface for input and generation
- Batch processing support
- Custom voice/style controls
- Cloud deployment for scalable generation
- Performance optimisation for large workloads

## Author

Hugo Wynn Thomas
Computer Science Graduate — University of Melbourne

GitHub: https://github.com/hubott

LinkedIn: https://linkedin.com/in/hugo-wynn-thomas-7aa021251

## License
MIT
