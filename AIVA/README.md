# AIVA • Animated lesson studio

Create 3–10 minute videos with MP4, SRT and editable scene text. English, Hindi and Bengali are available. The default export is 1920 × 1080 at 24 fps. Choose 720p for smaller exports. New teaching graphics are drawn at 1080p with 12 animation updates per second. Legacy presets and image scenes use 720p sources. The app checks both media streams before returning a download.

## Run locally without paid services

Use Python 3.12. On Debian or Ubuntu install the media tools and fonts first.

```sh
sudo apt install ffmpeg espeak-ng fonts-noto-core fonts-dejavu-core
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

On Windows use .venv\Scripts\Activate.ps1. Install FFmpeg and FFprobe on PATH with libx264 and subtitles support. Install eSpeak NG on PATH and the Noto Sans fonts for your language. Linux is the tested platform.

1. Select **Fractions demo**, English, Offline voice, Smart automatic and 1080p. Click **Prepare scenes**. Explore the visual controls, preview frames, then click **Render video**. The included script tests eight scenes and needs no external API.
2. For another subject choose **My script**. Paste 450–500 words as a starting point, in the chosen language. Separate 8–16 scenes with blank lines. Each can contain up to 1,000 characters. A script is read as written. Use Animation only and Offline voice for fully local generation.
3. Edit each heading. Choose **Guided explanation** for concepts, **Process steps** for a sequence or **Question and answer** for a timed reveal. Supply up to three concise visual lines per scene. Automatic points use excerpts and should be checked. Put the question in the heading and the answer in the visual field. Time your spoken answer to follow the reveal, about halfway through the scene.
4. For fractions select a wheel, bar, comparison, number line or quiz. Set the shaded count and total equal parts. Both must be 1–12, with shaded count no greater than total. Comparison doubles both values. The quiz shows its answer after 65% of the scene. These controls change the drawing. Update the spoken script to match.
5. Legacy options include AIVA, force and motion, a water molecule, formulas, equations and diagrams. Their labels use English. Use ASCII text for these, with up to 22 formula characters, four steps of 38 characters or four diagram nodes of 12 characters.
6. The generator measures narration before animating. Below 180 seconds, add an example or a question using the suggested word count. Over 600 seconds, shorten or split the script. No automatic looping. Captions only estimates duration at 130 words per minute.
7. Save MP4, captions and JSON before closing the session. The JSON records the storyboard for reference. It cannot be reimported. Temporary media is cleaned when a job exits. For slower machines use fewer scenes or lesson cards. Even at 720p the new drawings are prepared in Full HD.

## Local AI planning (optional)

Run Ollama on the same machine as Streamlit. Install the model with `ollama pull qwen2.5:7b` and start Ollama if it is not running. Select **Local AI (Ollama)**. The app uses 127.0.0.1 port 11434 and requests JSON. Override OLLAMA_MODEL in the environment for another locally installed model. Check hardware capacity, model license, facts, timing and labels. Some models need a retry or manual editing. No local AI is required for My script.

## Speech and captions

Offline English uses the FFmpeg Flite filter with the SLT voice when available. Otherwise it uses eSpeak NG, which also provides Hindi and Bengali. These voices can sound synthetic. English Flite captions use measured sentence boundaries with approximate word timing. Other voices use proportional phrase timing. Install fonts for your script. Review pronunciation, numbers and technical terms.

## Optional cloud features

For Streamlit deployment upload this folder's contents to GitHub, including packages.txt. Select app.py and Python 3.12. Shared hosts can run out of memory or time during long exports. Local AI requires a model server on the app host. The desktop machine is recommended for Full HD.

Only add the credentials you need to Streamlit Secrets or the environment. Never commit real credentials. Restrict access to any app using paid keys.

```toml
GROQ_API_KEY = "replace-me"
HF_TOKEN = "replace-me"
LLM_MODEL = "llama-3.3-70b-versatile"
IMAGE_MODEL = "black-forest-labs/FLUX.1-schnell"
```

Groq receives lesson material in AI planner mode. Hugging Face can receive prompts when AI images or Smart automatic is selected with a token. Female Teacher and Male Teacher send narration to Edge TTS. Provider access, pricing and model availability vary. Use Offline voice, Animation only and My script to keep lesson processing local.

## Verification

Run `python -m unittest -v`. Short test fixtures bypass the duration floor only within selected tests. A separate test checks rejection of short lessons. Local AI and Edge TTS responses are simulated in tests. The included fractions lesson was rendered using real Flite speech and FFmpeg. No live model, remote service, Windows or eSpeak NG pronunciation tests were performed.
