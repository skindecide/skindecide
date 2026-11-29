"""blowout of the day (video6): ~20s silent cut, picture untouched (only cut + downscale 4K->1080)."""
import json, os, subprocess
SRC = "raw.mp4"
SHOTS = [  # v3 (zijkant links-kijkend eruit)
    (21.8, 22.7, "opening voorkant, rustig (titel)"),
    (2.3, 2.6, "rondje: zijkant"),
    (3.1, 3.4, "rondje: achterkant"),
    (53.0, 54.3, "pin eruit, lange krul zwaait naar beneden"),
    (104.1, 105.5, "pin eruit, spiraalkrul rolt af en valt"),
    (112.2, 113.4, "bovenkant los, haar zwiept"),
    (126.2, 127.2, "bovenkant: lok zwiept los"),
    (134.4, 135.6, "bovenkant: laatste pin, haar zwiept omhoog"),
    (151.6, 152.8, "alle krullen (glorie-shot)"),
    (176.0, 177.4, "volume, normale afstand (vervangt close-up zwiep)"),
    (180.0, 181.4, "volume"),
    (186.0, 187.4, "volume, lach"),
    (348.0, 350.4, "eindresultaat: haar af, hoofd kantelen, lach"),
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
