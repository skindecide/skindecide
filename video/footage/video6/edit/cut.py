"""blowout of the day (video6): ~20s silent cut, picture untouched (only cut + downscale 4K->1080)."""
import json, os, subprocess
SRC = "raw.mp4"
SHOTS = [  # v1 (formule; geen sjaal en geen airwrap in deze opname)
    (5.6, 6.5, "opening voorkant, rustig, handen omlaag (titel)"),
    (2.3, 2.6, "rondje: zijkant"),
    (3.1, 3.4, "rondje: achterkant"),
    (52.6, 54.0, "zijlok valt"),
    (59.6, 60.6, "krul valt links"),
    (69.3, 70.5, "lange krullen komen los"),
    (104.1, 105.3, "spiraalkrul rolt af"),
    (112.2, 113.4, "bovenkant los, haar zwiept"),
    (134.4, 135.6, "bovenkant: laatste pin, haar zwiept omhoog"),
    (151.6, 152.8, "alle krullen (glorie-shot)"),
    (169.6, 171.0, "haarzwiep voorover"),
    (180.0, 181.4, "volume"),
    (186.0, 187.4, "volume, lach"),
    (315.0, 317.4, "achterkant, mooi in het midden"),
    (362.0, 364.2, "eindresultaat: haar af, handen vrij, lach"),
]
COLOR = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
os.makedirs("edit/clips", exist_ok=True)
lines = []
for i, shot in enumerate(SHOTS):
    out = f"edit/clips/shot{i:02d}.mp4"
    if shot[0] == "freeze":
        _, t, hold, _ = shot
        args = ["-ss", str(t), "-i", SRC, "-map", "0:v:0", "-an", "-vf",
                f"scale=1080:1920:flags=lanczos,trim=end_frame=1,setpts=PTS-STARTPTS,"
                f"tpad=stop_mode=clone:stop_duration={hold}", "-t", f"{hold:.3f}"]
    else:
        s0, e0, _ = shot
        args = ["-ss", str(s0), "-i", SRC, "-t", f"{e0 - s0:.3f}", "-map", "0:v:0", "-an",
                "-vf", "scale=1080:1920:flags=lanczos"]
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args,
                    "-r", "60", "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p",
                    *COLOR, out], check=True)
    lines.append(f"file '{os.path.abspath(out)}'")
open("edit/clips/list.txt", "w").write("\n".join(lines) + "\n")
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0",
                "-i", "edit/clips/list.txt", "-c", "copy", "edit/base.mp4"], check=True)
total = sum(x[2] if x[0] == 'freeze' else x[1] - x[0] for x in SHOTS)
json.dump({"version": 1, "sources": {"raw": SRC}, "output": "1080x1920@60, silent",
           "title": "another day | another blowout",
           "ranges": [({"source": "raw", "freeze_at": x[1], "hold": x[2], "beat": x[3]} if x[0] == "freeze" else {"source": "raw", "start": x[0], "end": x[1], "beat": x[2]}) for x in SHOTS],
           "total_duration_s": round(total, 2)}, open("edit/edl.json", "w"), indent=2, ensure_ascii=False)
print(f"{len(SHOTS)} shots, {total:.1f}s")
