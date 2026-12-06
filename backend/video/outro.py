"""Append an outro (template) video to the end of a rendered clip.

Hard cut only: no transition, no filter, no effect at the join. The outro is
conformed to the clip (same canvas size, frame rate, audio rate and channels)
and the two parts are joined with the FFmpeg concat filter.
"""
import json
import os
import subprocess
import time
from pathlib import Path
from typing import Any, Dict, Optional

OUTRO_ALLOWED_EXT = (".mp4", ".mov", ".webm")


def probe_media(path: str) -> Dict[str, Any]:
    """Return width, height, fps, duration, has_audio and audio sample rate."""
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries",
        "format=duration:stream=codec_type,width,height,r_frame_rate,sample_rate,channels",
        "-of", "json", str(path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
    if res.returncode != 0 or not res.stdout:
        raise RuntimeError("Could not read the video file (ffprobe failed).")
    data = json.loads(res.stdout)
    streams = data.get("streams", [])
    v = next((s for s in streams if s.get("codec_type") == "video" and s.get("width")), None)
    if not v:
        raise RuntimeError("The file has no video stream.")
    a = next((s for s in streams if s.get("codec_type") == "audio"), None)
    fps = 30.0
    r = str(v.get("r_frame_rate", "30/1"))
    try:
        if "/" in r:
            n, d = r.split("/")
            fps = float(n) / max(1.0, float(d))
        else:
            fps = float(r)
    except Exception:
        fps = 30.0
    if fps <= 0 or fps > 240:
        fps = 30.0
    return {
        "width": int(v["width"]),
        "height": int(v["height"]),
        "fps": fps,
        "duration": float((data.get("format") or {}).get("duration") or 0.0),
        "has_audio": a is not None,
        "sample_rate": int(a.get("sample_rate") or 48000) if a else 48000,
        "channels": int(a.get("channels") or 2) if a else 2,
    }


def _wm_overlay(watermark: Dict[str, Any], canvas_w: int, temp_dir: Path):
    """Build (extra input args, filter chain list, wm input count) for the outro watermark."""
    opacity = max(0.05, min(1.0, float(watermark.get("opacity", 0.8))))
    xr = max(-1.0, min(2.0, float(watermark.get("x_percent", 90.0)) / 100.0))
    yr = max(-1.0, min(2.0, float(watermark.get("y_percent", 8.0)) / 100.0))
    size = float(watermark.get("size", 20.0))
    if size <= 0:
        return None
    wm_type = watermark.get("type") or "image"
    img_path = None
    prep = None
    if wm_type == "image" and watermark.get("image_path") and os.path.exists(watermark["image_path"]):
        img_path = watermark["image_path"]
        w = max(16, min(5400, int(canvas_w * size / 100.0)))
        prep = f"format=rgba,colorchannelmixer=aa={opacity:.2f},scale={w}:-1"
    elif watermark.get("text") and str(watermark["text"]).strip():
        from backend.video_engine import render_text_watermark_png
        font_size = max(14, min(900, int(180 * size / 100.0)))
        png = temp_dir / f"outro_wm_{int(time.time() * 1000)}.png"
        rendered = render_text_watermark_png(
            text=str(watermark["text"]).strip(),
            output_png_path=str(png),
            font_name="Montserrat",
            font_size=font_size,
            border_width=max(2, int(font_size * 0.055)),
        )
        if rendered and os.path.exists(rendered):
            img_path = rendered
            prep = f"format=rgba,colorchannelmixer=aa={opacity:.2f}"
    if not img_path:
        return None
    return img_path, prep, xr, yr


def append_outro(
    main_path: str,
    outro_path: str,
    output_path: str,
    temp_dir: Path,
    watermark: Optional[Dict[str, Any]] = None,
) -> str:
    """Join main_path + outro_path into output_path (hard cut). Returns output_path.

    watermark: optional dict (type, image_path, text, size, opacity 0-1,
    x_percent, y_percent) applied to the outro part only.
    """
    if not os.path.exists(outro_path):
        raise RuntimeError("Outro file not found. Upload it again.")
    m = probe_media(main_path)
    o = probe_media(outro_path)
    w, h = m["width"], m["height"]
    w -= w % 2
    h -= h % 2
    fps = round(m["fps"], 3)
    sr = m["sample_rate"] if m["has_audio"] else 48000
    layout = "mono" if (m["has_audio"] and m["channels"] == 1) else "stereo"

    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(main_path), "-i", str(outro_path)]
    chains = []

    # Main part: normalize only so both inputs share the same parameters; no visual change.
    chains.append(f"[0:v]fps={fps},setsar=1,format=yuv420p[v0]")
    if m["has_audio"]:
        chains.append(f"[0:a]aresample={sr},aformat=sample_fmts=fltp:channel_layouts={layout}[a0]")
    else:
        chains.append(
            f"anullsrc=r={sr}:cl={layout},atrim=duration={m['duration']:.3f},asetpts=PTS-STARTPTS[a0]"
        )

    # Outro: fit inside the canvas with black bars (keeps its full picture), same fps.
    outro_v = (
        f"[1:v]scale={w}:{h}:force_original_aspect_ratio=decrease,"
        f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1,fps={fps},format=yuv420p"
    )
    wm = _wm_overlay(watermark, w, temp_dir) if watermark else None
    if wm:
        img_path, prep, xr, yr = wm
        cmd += ["-i", str(img_path)]
        chains.append(outro_v + "[ov]")
        chains.append(f"[2:v]{prep}[wm]")
        chains.append(
            f"[ov][wm]overlay=x='main_w*{xr:.4f}-overlay_w/2':y='main_h*{yr:.4f}-overlay_h/2':eval=init,"
            "format=yuv420p[v1]"
        )
    else:
        chains.append(outro_v + "[v1]")

    if o["has_audio"]:
        chains.append(
            f"[1:a]aresample={sr},aformat=sample_fmts=fltp:channel_layouts={layout},"
            f"apad=whole_dur={o['duration']:.3f},atrim=duration={o['duration']:.3f}[a1]"
        )
    else:
        # Silent audio so the concat has a matching audio stream.
        chains.append(
            f"anullsrc=r={sr}:cl={layout},atrim=duration={o['duration']:.3f},asetpts=PTS-STARTPTS[a1]"
        )

    chains.append("[v0][a0][v1][a1]concat=n=2:v=1:a=1[vout][aout]")

    cmd += [
        "-filter_complex", ";".join(chains),
        "-map", "[vout]", "-map", "[aout]",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
        "-c:a", "aac", "-b:a", "192k", "-ar", str(sr),
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        str(output_path),
    ]
    timeout = max(120, int((m["duration"] + o["duration"]) * 6) + 60)
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if res.returncode != 0 or not os.path.exists(output_path) or os.path.getsize(output_path) < 1000:
        if os.path.exists(output_path):
            try:
                os.unlink(output_path)
            except Exception:
                pass
        raise RuntimeError(f"Outro join failed: {(res.stderr or '')[-300:]}")
    return str(output_path)


def append_outro_in_place(main_path: str, outro_path: str, temp_dir: Path, watermark: Optional[Dict[str, Any]] = None) -> str:
    """Replace main_path with main+outro. On failure the original file is kept and the error is raised."""
    tmp_out = str(Path(main_path).with_suffix(".outro.mp4"))
    append_outro(main_path, outro_path, tmp_out, temp_dir, watermark)
    os.replace(tmp_out, main_path)
    return main_path
