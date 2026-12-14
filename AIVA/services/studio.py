from pathlib import Path
from tempfile import TemporaryDirectory
import math, shutil, re
from PIL import Image, ImageDraw, ImageFont
from services.video_service import build_video
from services.timeline import captions
from services.local_voice import speak
from services.motion import animate, TYPES

MIN_SECONDS = 180
from services.animation_service import create_animation_video
from services.tts_service import generate_voice
from services.image_service import generate_scene_image
from config.settings import HF_TOKEN


def script_plan(source):
    parts = re.split(r"\n\s*\n", source.strip())
    if not source.strip() or len(parts) > 16 or any(len(p) > 1000 for p in parts):
        raise ValueError("Use 1–16 paragraphs, each up to 1,000 characters.")
    return [
        dict(
            narration=p.strip(),
            on_screen_text=" ".join(p.split()[:7])[:80],
            visual_type="animated_text",
        )
        for p in parts
    ]


def card(path, title, n, total):
    image = Image.new("RGB", (1280, 720), "#0c1c34")
    d = ImageDraw.Draw(image)
    for r in (380, 320, 260, 200, 140):
        d.ellipse((1260 - r, 90 - r, 1260 + r, 90 + r), outline="#204362", width=3)
    d.rounded_rectangle((90, 102, 165, 109), 4, fill="#54ddc7")
    d.text(
        (90, 135),
        f"LESSON    /    {n:02}   OF   {total:02}",
        font=ImageFont.truetype("DejaVuSans.ttf", 24),
        fill="#70e2ce",
    )
    script = (
        "Devanagari"
        if re.search("[\u0900-\u097f]", title)
        else "Bengali" if re.search("[\u0980-\u09ff]", title) else ""
    )
    for size in range(64, 19, -2):
        try:
            font = ImageFont.truetype(f"NotoSans{script}-Bold.ttf", size)
        except OSError:
            if script:
                raise RuntimeError(
                    "Install Noto Sans " + script + " fonts to render this lesson."
                )
            font = ImageFont.truetype("DejaVuSans-Bold.ttf", size)
        lines = [""]
        for word in title.split():
            candidate = (lines[-1] + " " + word).strip()
            if font.getlength(candidate) > 1080:
                lines.append(word)
            else:
                lines[-1] = candidate
        if len(lines) <= 3 and max(map(font.getlength, lines)) <= 1080:
            break
    else:
        raise ValueError("Shorten the heading in scene " + str(n))
    d.multiline_text((90, 225), "\n".join(lines), font=font, fill="white", spacing=14)
    for i in range(total):
        x = 90 + i * 1100 / total
        d.rectangle(
            (x, 520, x + 1100 / total - 10, 525), fill="#54ddc7" if i < n else "#34516b"
        )
    image.save(path)


def render(
    scenes,
    language="English",
    voice="Captions only",
    rate=0,
    mode="Lesson cards",
    burn=True,
    music=False,
    progress=lambda *args: None,
    hd=True,
):
    if not all(shutil.which(x) for x in ("ffmpeg", "ffprobe")):
        raise RuntimeError("Install FFmpeg and FFprobe and add them to PATH.")
    if not 1 <= len(scenes) <= 16 or any(
        not s["narration"].strip() or len(s["narration"]) > 1000 for s in scenes
    ):
        raise ValueError("Each scene needs 1–1,000 characters of narration.")
    clips = []
    report = []
    with TemporaryDirectory(prefix="lesson_") as tmp:
        folder = Path(tmp)
        tracks = []
        segments = []
        for n, s in enumerate(scenes, 1):
            progress(
                0.25 * (n - 1) / len(scenes), f"Preparing scene {n} of {len(scenes)}"
            )
            text = s["narration"]
            title = s["on_screen_text"].strip() or " ".join(text.split()[:7])[:80]
            audio = None
            seconds = max(3, len(text.split()) * 60 / 130)
            parts = []
            if voice == "Offline voice":
                audio, seconds, parts = speak(text, language, folder, n, rate)
            elif voice != "Captions only":
                audio, seconds = generate_voice(
                    text, language, folder / f"{n}.mp3", voice, rate
                )
            frames = math.ceil(seconds * 24)
            tracks.append((audio, frames))
            segments.append(parts)
        actual = sum(f for _, f in tracks) / 24
        if actual < MIN_SECONDS:
            extra = math.ceil(
                sum(len(s["narration"].split()) for s in scenes)
                * (MIN_SECONDS / actual - 1)
            )
            raise ValueError(
                f"Lesson is {actual:.1f} seconds. Add about {extra} words, such as a worked example and a practice question, to reach 3 minutes."
            )
        if actual > 600:
            raise ValueError(
                "Lesson exceeds ten minutes. Split it into smaller lessons."
            )
        for n, (s, (audio, frames)) in enumerate(zip(scenes, tracks), 1):
            progress(
                0.25 + 0.55 * (n - 1) / len(scenes),
                f"Animating scene {n} of {len(scenes)}",
            )
            text = s["narration"]
            title = s["on_screen_text"].strip() or " ".join(text.split()[:7])[:80]
            kind = s.get("visual_type")
            path = folder / f"{n}.png"
            motion = "still"
            label = "Lesson card"

            def valid(items, limit):
                return (
                    isinstance(items, list)
                    and 1 <= len(items) <= 4
                    and all(
                        isinstance(x, str)
                        and x.strip()
                        and len(x) <= limit
                        and x.isascii()
                        for x in items
                    )
                )

            supported = (
                kind in ("physics", "chemistry", "aiva")
                or (kind == "formula" and valid([s.get("formula")], 22))
                or (
                    kind == "diagram"
                    and title.isascii()
                    and len(title) <= 40
                    and valid(s.get("nodes"), 12)
                )
                or (kind == "equation" and valid(s.get("steps"), 38))
            )
            if mode in ("Smart automatic", "Animation only") and (
                kind in TYPES
                or kind == "animated_text"
                or (
                    not supported
                    and (mode == "Animation only" or kind != "ai_image" or not HF_TOKEN)
                )
            ):
                kind = kind if kind in TYPES else "ideas"
                path = path.with_suffix(".mp4")
                animate(dict(s, visual_type=kind), n, len(scenes), frames, path)
                label = TYPES[kind]
            elif mode in ("Smart automatic", "Animation only") and supported:
                path = path.with_suffix(".mp4")
                create_animation_video(
                    kind,
                    path,
                    frames / 24,
                    title=title,
                    formula=s.get("formula"),
                    nodes=s.get("nodes"),
                    steps=s.get("steps"),
                )
                label = kind.capitalize()
            elif mode == "Animation only":
                path = path.with_suffix(".mp4")
                create_animation_video("aiva", path, frames / 24)
                label = "AIVA"
            elif HF_TOKEN and (
                mode == "AI images"
                or (mode == "Smart automatic" and kind == "ai_image")
            ):
                _, ok = generate_scene_image(
                    s.get("image_prompt") or text, title, title, n, path
                )
                if ok:
                    label = "AI image"
                    motion = s.get("animation", "zoom")
                else:
                    card(path, title, n, len(scenes))
                    label = "Lesson card (image request failed)"
            else:
                card(path, title, n, len(scenes))
            clips.append((path, audio, frames, motion))
            report.append(
                {"Scene": n, "Visual": label, "Seconds": round(frames / 24, 2)}
            )
        progress(0.85, "Encoding and checking MP4")
        srt = captions(scenes, clips, segments, folder / "lesson.srt")
        return (
            build_video(folder, clips, burn or voice == "Captions only", music, hd),
            srt.read_bytes(),
            report,
        )
