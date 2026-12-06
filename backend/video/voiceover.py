"""Add the title voice-over to the start of a rendered clip.

Always: the voice is mixed in at the start. Optional:
- duck: lower the original audio while the voice plays (eased back, no click),
- freeze: hold the first frame while the title is read, then the video plays (clip gets longer),
- center_text: show the title as large text in the middle of the screen while it is read.

Without freeze and center_text the picture is copied untouched.
"""
import os
import subprocess
import wave
from pathlib import Path
from typing import Optional

from backend.video.outro import probe_media

HOLD_PAD = 0.25  # seconds of stillness after the last word before the video moves


def voice_duration(voice_path: str) -> float:
    with wave.open(str(voice_path), "rb") as w:
        return w.getnframes() / float(w.getframerate() or 1)


def render_center_text_png(text: str, width: int, height: int, out_png: str, text_case: str = "uppercase") -> str:
    """Transparent canvas-size PNG with the title wrapped and centered, white with a dark outline."""
    from PIL import Image, ImageDraw
    from backend.video_engine import get_font

    t = (text or "").strip()
    if text_case == "uppercase":
        t = t.upper()
    elif text_case == "lowercase":
        t = t.lower()
    size = max(28, int(width * 0.085))
    max_w = int(width * 0.84)
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    def wrap(font):
        lines, cur = [], ""
        for word in t.split():
            trial = (cur + " " + word).strip()
            if draw.textlength(trial, font=font) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    font = get_font("Outfit", size)
    lines = wrap(font)
    while len(lines) > 5 and size > 28:  # very long titles: shrink instead of overflowing
        size = int(size * 0.88)
        font = get_font("Outfit", size)
        lines = wrap(font)
    line_h = int(size * 1.18)
    y = (height - line_h * len(lines)) // 2
    outline = max(2, int(size * 0.07))
    for ln in lines:
        w = draw.textlength(ln, font=font)
        x = (width - w) / 2
        draw.text((x, y), ln, font=font, fill=(255, 255, 255, 255), stroke_width=outline, stroke_fill=(0, 0, 0, 255))
        y += line_h
    img.save(out_png)
    return out_png


def mix_voiceover(
    main_path: str,
    voice_path: str,
    output_path: str,
    volume: float = 1.0,
    duck: bool = True,
    duck_level: float = 0.3,
    freeze: bool = False,
    center_text: Optional[str] = None,
    text_case: str = "uppercase",
    temp_dir: Optional[Path] = None,
) -> str:
    m = probe_media(main_path)
    vdur = voice_duration(voice_path)
    hold = vdur + HOLD_PAD if freeze else 0.0
    text_until = (hold if freeze else vdur + 0.1)

    vol = max(0.0, min(2.0, float(volume)))
    level = max(0.0, min(1.0, float(duck_level)))
    sr = m["sample_rate"] if m["has_audio"] else 48000
    layout = "mono" if (m["has_audio"] and m["channels"] == 1) else "stereo"
    fade = 0.3
    total = m["duration"] + hold

    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(main_path), "-i", str(voice_path)]
    png_path = None
    want_text = bool(center_text and center_text.strip())
    if want_text:
        w, h = m["width"] - m["width"] % 2, m["height"] - m["height"] % 2
        png_path = str(Path(temp_dir or Path(output_path).parent) / f"title_center_{os.getpid()}_{int(vdur * 1000)}.png")
        render_center_text_png(center_text, w, h, png_path, text_case)
        cmd += ["-i", png_path]

    chains = [f"[1:a]aresample={sr},aformat=sample_fmts=fltp:channel_layouts={layout},volume={vol:.3f}[a1]"]

    # picture
    vlabel = "0:v:0"
    reencode = freeze or want_text
    if freeze:
        chains.append(f"[0:v]tpad=start_duration={hold:.3f}:start_mode=clone[vf]")
        vlabel = "[vf]"
    if want_text:
        src = "[vf]" if freeze else "[0:v]"
        chains.append(f"{src}[2:v]overlay=0:0:enable='lt(t,{text_until:.3f})',format=yuv420p[vout]")
        vlabel = "[vout]"

    # sound
    if m["has_audio"]:
        base = f"[0:a]aresample={sr},aformat=sample_fmts=fltp:channel_layouts={layout}"
        if freeze:
            # the original sound starts when the picture starts moving
            chains.append(f"{base},adelay={int(hold * 1000)}:all=1[a0]")
        elif duck and level < 0.999:
            expr = (
                f"if(lt(t,{vdur:.3f}),{level:.3f},"
                f"if(lt(t,{vdur + fade:.3f}),{level:.3f}+(1-{level:.3f})*(t-{vdur:.3f})/{fade},1))"
            )
            chains.append(f"{base},volume='{expr}':eval=frame[a0]")
        else:
            chains.append(f"{base}[a0]")
        chains.append("[a0][a1]amix=inputs=2:duration=first:normalize=0:dropout_transition=0,alimiter=limit=0.95:level=0[aout]")
    else:
        chains.append(f"[a1]apad=whole_dur={total:.3f},atrim=duration={total:.3f}[aout]")

    cmd += ["-filter_complex", ";".join(chains), "-map", vlabel, "-map", "[aout]"]
    if reencode:
        cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p"]
    else:
        cmd += ["-c:v", "copy"]
    cmd += ["-c:a", "aac", "-b:a", "192k", "-ar", str(sr), "-movflags", "+faststart", str(output_path)]

    timeout = max(120, int(total * (8 if reencode else 4)) + 60)
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    finally:
        if png_path and os.path.exists(png_path):
            try:
                os.unlink(png_path)
            except Exception:
                pass
    if res.returncode != 0 or not os.path.exists(output_path) or os.path.getsize(output_path) < 1000:
        if os.path.exists(output_path):
            try:
                os.unlink(output_path)
            except Exception:
                pass
        raise RuntimeError(f"Voice mix failed: {(res.stderr or '')[-300:]}")
    return str(output_path)


def mix_voiceover_in_place(main_path: str, voice_path: str, **kw) -> str:
    tmp = str(Path(main_path).with_suffix(".voice.mp4"))
    mix_voiceover(main_path, voice_path, tmp, **kw)
    os.replace(tmp, main_path)
    return main_path
