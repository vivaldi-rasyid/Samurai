"""Mix a title voice-over into the start of a rendered clip.

The picture is copied untouched. Original audio is optionally lowered (ducked) while the voice
plays and eased back, so there is no click at the end of the voice.
"""
import os
import subprocess
from pathlib import Path
from typing import Optional

from backend.video.outro import probe_media


def mix_voiceover(
    main_path: str,
    voice_path: str,
    output_path: str,
    volume: float = 1.0,
    duck: bool = True,
    duck_level: float = 0.3,
) -> str:
    m = probe_media(main_path)
    import wave
    with wave.open(str(voice_path), "rb") as w:
        vdur = w.getnframes() / float(w.getframerate() or 1)

    vol = max(0.0, min(2.0, float(volume)))
    level = max(0.0, min(1.0, float(duck_level)))
    sr = m["sample_rate"] if m["has_audio"] else 48000
    layout = "mono" if (m["has_audio"] and m["channels"] == 1) else "stereo"
    fade = 0.3

    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(main_path), "-i", str(voice_path)]
    chains = [
        f"[1:a]aresample={sr},aformat=sample_fmts=fltp:channel_layouts={layout},volume={vol:.3f}[a1]",
    ]
    if m["has_audio"]:
        if duck and level < 0.999:
            expr = (
                f"if(lt(t,{vdur:.3f}),{level:.3f},"
                f"if(lt(t,{vdur + fade:.3f}),{level:.3f}+(1-{level:.3f})*(t-{vdur:.3f})/{fade},1))"
            )
            chains.append(
                f"[0:a]aresample={sr},aformat=sample_fmts=fltp:channel_layouts={layout},"
                f"volume='{expr}':eval=frame[a0]"
            )
        else:
            chains.append(f"[0:a]aresample={sr},aformat=sample_fmts=fltp:channel_layouts={layout}[a0]")
        chains.append("[a0][a1]amix=inputs=2:duration=first:normalize=0:dropout_transition=0,alimiter=limit=0.95:level=0[aout]")
    else:
        chains.append(f"[a1]apad=whole_dur={m['duration']:.3f},atrim=duration={m['duration']:.3f}[aout]")

    cmd += [
        "-filter_complex", ";".join(chains),
        "-map", "0:v:0", "-map", "[aout]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", str(sr),
        "-movflags", "+faststart", str(output_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=max(120, int(m["duration"] * 4) + 60))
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
