import json
from demo import demo
from services.motion import TYPES, painter
import streamlit as st
from config.settings import GROQ_API_KEY, HF_TOKEN
from services.llm_service import generate_scene_plan
from services.studio import render, script_plan

st.set_page_config(page_title="AIVA • Lesson Studio", layout="wide")
st.caption("AIVA   /   EDUCATIONAL VIDEO STUDIO")
st.title("Turn a lesson into a video")
state = st.session_state
with st.sidebar:
    st.header("Lesson settings")
    language = st.selectbox("Language", ["English", "Hindi", "Bengali"])
    level = st.selectbox(
        "Education level",
        ["Class 5", "Class 8", "Class 10", "Class 12", "College", "General"],
    )
    subject = st.selectbox(
        "Subject",
        [
            "General",
            "Mathematics",
            "Physics",
            "Chemistry",
            "Biology",
            "Computer Science",
            "History",
            "Geography",
        ],
    )
    st.header("Export settings")
    mode = st.selectbox(
        "Visuals", ["Smart automatic", "Lesson cards", "AI images", "Animation only"]
    )
    if mode in ("AI images", "Smart automatic"):
        st.caption(
            "Image prompts go to Hugging Face."
            if HF_TOKEN
            else "No HF_TOKEN. Lesson cards replace AI images."
        )
    voice = st.selectbox(
        "Narration",
        ["Offline voice", "Female Teacher", "Male Teacher", "Captions only"],
    )
    silent = voice == "Captions only"
    if voice == "Offline voice":
        st.caption("Local synthesis with Flite or eSpeak NG. No API key needed.")
    elif not silent:
        st.caption("Narration text goes to Microsoft Edge TTS.")
    rate = st.slider("Speech speed (%)", -15, 15, 0, 5, disabled=silent)
    burn = st.checkbox("Show captions in video", True, disabled=silent)
    music = st.checkbox("Soft background tones")
    hd = st.selectbox("Resolution", ["1080p Full HD", "720p HD"]) == "1080p Full HD"
    st.caption("3–10 minutes  ·  24 fps  ·  MP4")
    if st.button("Clear project"):
        state.clear()
        st.rerun()
choice = st.radio(
    "1   Choose a starting point",
    ["AI planner", "My script", "Fractions demo", "Local AI (Ollama)"],
    horizontal=True,
    index=1,
)
local = choice == "Local AI (Ollama)"
ai = local or choice == "AI planner"
sample = choice == "Fractions demo"
if ai:
    st.caption(
        "Ollama must run on the same computer as this app. Choose Animation only for local visuals."
        if local
        else "Groq adapts the source to your language, subject and level. Review the result for accuracy."
    )
    duration = st.slider("Target length in seconds (approximate)", 180, 420, 180, 30)
    if not local and not GROQ_API_KEY:
        st.warning("Set GROQ_API_KEY in Secrets or select My script.")
elif sample:
    st.info(
        "Eight scenes • English • Grade 5. Choose English, Smart automatic and Offline voice for the worked example."
    )
else:
    st.caption(
        "Separate scenes with blank lines. Use up to 16 scenes, 1,000 characters each. Aim for 450–500 words for three minutes. For local rendering choose Offline voice and Animation only."
    )
source = (
    "Fractions demo"
    if sample
    else st.text_area(
        "Lesson material" if ai else "Script", height=160, max_chars=18000, key="source"
    )
)
if st.button(
    "Prepare scenes", type="primary", disabled=ai and not local and not GROQ_API_KEY
):
    try:
        if not source.strip():
            raise ValueError("Enter your lesson first.")
        with st.spinner("Preparing your storyboard…"):
            scenes = (
                generate_scene_plan(
                    source,
                    language,
                    f"{level}, subject {subject}",
                    duration,
                    local=local,
                )["scenes"]
                if ai
                else demo() if sample else script_plan(source)
            )
        state.version = state.get("version", 0) + 1
        state.plan = scenes
        state.inputs = (source, language, ai, level, subject, duration if ai else None)
    except ValueError as exc:
        st.error("Invalid AI storyboard. Retry or use My script." if ai else str(exc))
    except Exception:
        st.error(
            "Check your local Ollama server and model, or use My script."
            if local
            else "Planning failed. Check your Groq key, model and quota, or use My script."
        )
if "plan" in state:
    st.subheader("2   Review your scenes")
    if state.inputs != (source, language, ai, level, subject, duration if ai else None):
        st.warning(
            "Settings or source changed. Prepare scenes again to replace the storyboard. Export uses the text below and the current voice settings."
        )
    edited = []
    for i, original in enumerate(state.plan, 1):
        scene = original.copy()
        key = f"{state.version}-{i}"
        with st.expander(
            f"Scene {i}  ·  {scene['visual_type'].replace('_',' ').title()}",
            expanded=i == 1,
        ):
            scene["on_screen_text"] = st.text_input(
                "Heading", scene["on_screen_text"], key="h" + key, max_chars=120
            )
            scene["narration"] = st.text_area(
                "Narration", scene["narration"], key="n" + key, max_chars=1000
            )
            if mode in ("Smart automatic", "Animation only"):
                types = list(TYPES) + [
                    "animated_text",
                    "ai_image",
                    "aiva",
                    "formula",
                    "diagram",
                    "equation",
                    "physics",
                    "chemistry",
                ]
                labels = {
                    **TYPES,
                    "physics": "Force and motion",
                    "chemistry": "Water molecule",
                    "animated_text": ("Guided explanation (auto)"),
                    "ai_image": (
                        "AI image"
                        if mode == "Smart automatic"
                        else "Guided explanation (image disabled)"
                    ),
                }
                scene["visual_type"] = st.selectbox(
                    "Visual",
                    types,
                    index=types.index(scene["visual_type"]),
                    format_func=lambda t: labels.get(t, t.title()),
                    key="v" + key,
                )
                kind = scene["visual_type"]
                if kind in ("ideas", "flow", "reveal", "animated_text"):
                    scene["points"] = [
                        p.strip()
                        for p in st.text_area(
                            "Visual text • up to 3 lines. For a quiz, use the heading for the question and enter the answer here.",
                            "\n".join(scene.get("points", [])),
                            key="pts" + key,
                        ).splitlines()
                        if p.strip()
                    ]
                    if len(scene["points"]) > 3:
                        st.warning("Only the first three lines appear.")
                elif kind in TYPES:
                    scene["denominator"] = st.number_input(
                        "Equal parts",
                        1,
                        12,
                        scene.get("denominator", 4),
                        key="den" + key,
                    )
                    scene["numerator"] = st.number_input(
                        "Shaded parts",
                        1,
                        12,
                        scene.get("numerator", 1),
                        key="num" + key,
                    )
                if kind in TYPES or kind == "animated_text":
                    if st.checkbox("Preview animation frames", key="preview" + key):
                        try:
                            paint = painter(
                                dict(
                                    scene,
                                    visual_type=kind if kind in TYPES else "ideas",
                                ),
                                i,
                                len(state.plan),
                            )
                            st.image(
                                [
                                    paint(t).resize((480, 270))
                                    for t in (0.18, 0.55, 0.95)
                                ],
                                width=240,
                            )
                        except (RuntimeError, ValueError) as exc:
                            st.warning(str(exc))
            if mode == "AI images" or (
                mode == "Smart automatic" and scene["visual_type"] == "ai_image"
            ):
                scene["image_prompt"] = st.text_area(
                    "Image prompt",
                    scene.get("image_prompt", ""),
                    key="p" + key,
                    placeholder="Uses narration if blank",
                )
            if mode in ("Smart automatic", "Animation only"):
                for kind, field in [
                    ("formula", "formula"),
                    ("diagram", "nodes"),
                    ("equation", "steps"),
                ]:
                    if scene["visual_type"] == kind:
                        value = scene.get(field, "")
                        value = (
                            "\n".join(map(str, value))
                            if isinstance(value, list)
                            else str(value)
                        )
                        raw = st.text_area(
                            field.title() + " (one per line)", value, key=field + key
                        )
                        scene[field] = (
                            raw.strip() if field == "formula" else raw.splitlines()
                        )
        edited.append(scene)
    words = sum(len(item["narration"].split()) for item in edited)
    st.caption(
        f"{words} words • {words/130:.1f} minutes at 130 words per minute. Final timing uses the selected voice."
    )
    script = json.dumps(edited, ensure_ascii=False, indent=2)
    st.download_button(
        "Save storyboard",
        script,
        "storyboard.json",
        "application/json",
        on_click="ignore",
    )
    if st.button("Render video", type="primary"):
        bar = st.progress(0)
        try:
            state.result = render(
                edited, language, voice, rate, mode, burn, music, bar.progress, hd
            )
            state.export_script = script
            st.success("Export verified")
        except (RuntimeError, ValueError) as exc:
            st.error(str(exc))
        except Exception as exc:
            st.error(
                f"Export failed ({type(exc).__name__}). Try Lesson cards with Captions only. Check FFmpeg and fonts."
            )
        finally:
            bar.empty()
if "result" in state:
    st.subheader("Last successful export")
    video, captions, report = state.result
    st.video(video)
    a, b, c = st.columns(3)
    a.download_button(
        "Download MP4", video, "lesson.mp4", "video/mp4", on_click="ignore"
    )
    b.download_button(
        "Download SRT",
        captions,
        "lesson.srt",
        "application/x-subrip",
        on_click="ignore",
    )
    c.download_button(
        "Exported storyboard",
        state.export_script,
        "lesson.json",
        "application/json",
        on_click="ignore",
    )
    st.table(report)
