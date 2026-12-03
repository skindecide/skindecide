"""blowout of the day (video9): ~20s silent cut, picture untouched (only cut + downscale 4K->1080)."""
import json, os, subprocess
SRC = "raw.mp4"
SHOTS = [  # v1 (airwrap-blowout, geen pincurls; opening zonder gezicht)
    (251.0, 252.4, "opening: airwrap bovenop, gezicht verborgen (titel)"),
    (78.0, 79.4, "krul van de airwrap halen"),
    (96.6, 97.8, "krul springt los van de airwrap"),
    (175.2, 176.4, "airwrap bovenop, zijaanzicht"),
    (310.2, 311.8, "voorlok van de airwrap, krul valt"),
    (336.0, 337.4, "lok om de airwrap wikkelen"),
    (450.8, 452.0, "volume, grote golven"),
    (453.2, 454.4, "volume, handen door haar"),
    (616.8, 619.2, "eindresultaat: haar af, lach"),
]
COLOR = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
os.makedirs("edit/clips_hq", exist_ok=True)
lines = []
for i, shot in enumerate(SHOTS):
    out = f"edit/clips_hq/shot{i:02d}.mp4"
    if shot[0] == "freeze":
        _, t, hold, _ = shot
        args = ["-ss", str(t), "-i", SRC, "-map", "0:v:0", "-an", "-vf",
                f"scale=1080:1920:flags=lanczos+accurate_rnd+full_chroma_int,trim=end_frame=1,setpts=PTS-STARTPTS,"
                f"tpad=stop_mode=clone:stop_duration={hold}", "-t", f"{hold:.3f}"]
    else:
        s0, e0, _ = shot
        args = ["-ss", str(s0), "-i", SRC, "-t", f"{e0 - s0:.3f}", "-map", "0:v:0", "-an",
                "-vf", "scale=1080:1920:flags=lanczos+accurate_rnd+full_chroma_int"]
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args,
                    "-r", "60", "-c:v", "libx264", "-preset", "slow", "-crf", "10", "-pix_fmt", "yuv420p",
                    *COLOR, out], check=True)
    lines.append(f"file '{os.path.abspath(out)}'")
open("edit/clips_hq/list.txt", "w").write("\n".join(lines) + "\n")
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0",
                "-i", "edit/clips_hq/list.txt", "-c", "copy", "edit/base_hq.mp4"], check=True)
total = sum(x[2] if x[0] == 'freeze' else x[1] - x[0] for x in SHOTS)
json.dump({"version": 1, "sources": {"raw": SRC}, "output": "1080x1920@60, silent",
           "title": "another day | another blowout",
           "ranges": [({"source": "raw", "freeze_at": x[1], "hold": x[2], "beat": x[3]} if x[0] == "freeze" else {"source": "raw", "start": x[0], "end": x[1], "beat": x[2]}) for x in SHOTS],
           "total_duration_s": round(total, 2)}, open("edit/edl.json", "w"), indent=2, ensure_ascii=False)
print(f"{len(SHOTS)} shots, {total:.1f}s")
