# AIVA • Animated lesson studio

Create 2, 3, 4 or 5 minute videos with MP4, SRT and editable scene text. English, Hindi and Bengali are available. The default export is 1920 × 1080 at 24 fps. Choose 720p for smaller exports. New teaching graphics are drawn at 1080p with 12 animation updates per second. Legacy presets and image scenes use 720p sources. The app checks both media streams before returning a download.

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

## Upgrade the deployed Streamlit app

Extract the ZIP. In the GitHub repository root on main, upload the AIVA folder and packages.txt side by side. Merge into the existing AIVA folder. Do not put the project in AIVA/AIVA. Keep the main file path AIVA/app.py and Python 3.12. The root packages.txt installs FFmpeg, FFprobe, fonts and eSpeak NG on Streamlit. Use 720p for your first hosted test. Reboot after the dependency update if needed. Keep keys in Streamlit Secrets only.

## Continue an existing script

1. Select **My script** and choose 2, 3, 4 or 5 minutes. Paste only the text to narrate. Use the matching language. The original is spoken first, including any instructions or closing sentence you paste. Double line breaks mark scene boundaries. The splitter also divides long paragraphs, combines small ones if needed and verifies exact character preservation.
2. Under **Complete short scripts with Wikipedia**, select Groq on Streamlit, Ollama for a locally hosted model, or Off for no research. Groq requires GROQ_API_KEY. No search key is needed. Enter a search topic if the lesson is ambiguous. Wikipedia is the only search source in this release.
3. Click **Prepare scenes**. Real voices are synthesized at this step. Captions only uses an estimate of 130 words per minute. If short by over two seconds, expansion searches up to four Wikipedia article introductions in the selected language, with an English fallback when no articles are returned. A model writes a continuation with source numbers. Up to three writing passes are timed. Exact repeated sentences and invalid reference numbers are rejected. This cannot guarantee factual accuracy, relevance or detect all paraphrased repetitions. Review each linked article and check for inappropriate additions before sharing. For attribution retain article links from the JSON, credit Wikipedia contributors and review the relevant article licensing terms.
4. Review the locked **Original** scenes and editable **Web addition** scenes. Edit the source at the top and prepare again to change the original. Any changes to voice, speed, language or target require preparation again. Download the complete script as TXT or the storyboard with references as JSON. The storyboard is a record, not an import format.
5. Choose **Render video**. The app measures changed scenes and fits small timing differences with FFmpeg. It allows a measured duration within 10% of the target and rounds timing to whole frames. If the script is too long, choose a longer target or faster voice. If search fails or the new material is insufficient, refine your topic or supply another paragraph. No automatic truncation, looping or long silent padding. A lesson supports 16 scenes of up to 1,000 characters each, including additions.
6. Download the MP4 and SRT before closing the session. Temporary recordings are cached in memory for this session only. Clear project removes the session data.

## Examples and other modes

Try an English Class 5 lesson with the search topic **Water cycle** and the opening **After a rainstorm, a puddle appears in the schoolyard. By afternoon the puddle is gone. Where did the water go?** Select two minutes, Groq, Offline voice and Animation only. Check the continuation and sources before export.

**AI planner** and **Local AI (Ollama)** are separate topic-to-script tools. They create new scripts from prompts and may rewrite the input. Use **My script** for preservation and automatic web expansion. The built-in Fractions demo uses three minutes with English Offline voice at default speed.

Visual options include guided explanations, process steps, question reveals, fraction wheels, bar comparisons, number lines, equations and AIVA. Review automatic headings and excerpts. Use up to three short lines of visual text. Legacy formula, equation and diagram templates use short ASCII labels.

## Local AI planning (optional)

Run Ollama on the same machine as Streamlit. Install the model with `ollama pull qwen2.5:7b` and start Ollama if it is not running. Select **Local AI (Ollama)**. The app uses 127.0.0.1 port 11434 and requests JSON. Override OLLAMA_MODEL in the environment for another locally installed model. Check hardware capacity, model license, facts, timing and labels. Some models need a retry or manual editing. No local AI is required for My script.

## Speech and captions

Offline English uses the FFmpeg Flite filter with the SLT voice when available. Otherwise it uses eSpeak NG, which also provides Hindi and Bengali. These voices can sound synthetic. English Flite captions use measured sentence boundaries with approximate word timing. Other voices use proportional phrase timing. Install fonts for your script. Review pronunciation, numbers and technical terms.

## Optional cloud features

Shared hosts can run out of memory or time during long exports. Local AI requires a model server on the app host. The desktop machine is recommended for Full HD.

Only add the credentials you need to Streamlit Secrets or the environment. Never commit real credentials. Restrict access to any app using paid keys.

```toml
GROQ_API_KEY = "replace-me"
HF_TOKEN = "replace-me"
LLM_MODEL = "openai/gpt-oss-120b"
IMAGE_MODEL = "black-forest-labs/FLUX.1-schnell"
```

Groq receives the script and retrieved excerpts for Groq completion. Wikipedia receives the topic query. Groq also receives prompts in AI planner mode. Hugging Face can receive prompts when AI images or Smart automatic is selected with a token. Female Teacher and Male Teacher send narration to Edge TTS. Provider access, pricing and model availability vary. Use Offline voice, Animation only and My script with web expansion Off to keep lesson processing local.

## Verification

Run python -m unittest -v inside AIVA. Short fixtures bypass the duration guard only in tests. The suite checks all time choices, scene splitting, source references, original text integrity, Streamlit controls and media rendering. Provider responses are simulated for reproducibility. A local live Wikipedia query was tested separately. No live Groq, Ollama, Edge TTS or Hugging Face account was used. Verify your provider quotas, voice quality and deployment before public use.
