"""blowout of the day part 2 (video11): ~20s silent cut, picture untouched (only cut + downscale 4K->1080)."""
import json, os, subprocess
SRC = "raw.mp4"
SHOTS = [  # v4 (meer schone uitrol-shots zoals 31.2/68.8, chronologisch)
    (254.4, 255.4, "opening: achterkant krullen, gecentreerd, geen gezicht (titel)"),
    (31.2, 32.8, "paarse roller uitrollen, krul valt"),
    (43.8, 45.2, "paarse roller zijkant los"),
    (63.0, 64.4, "roze roller zijkant eruit, streng valt"),
    (68.8, 70.4, "roze roller uitrollen, krul valt"),
    (82.8, 84.4, "paarse roller afgerold, krul valt"),
    (101.8, 103.4, "roze roller afrollen, krul valt"),
    (157.0, 158.6, "roller zijkant afrollen, krul valt"),
    (188.4, 189.8, "paarse roller voorkant los afrollen"),
    (208.8, 210.2, "bovenste rollers eruit"),
    (228.2, 229.5, "volume, haar zwiept"),
    (272.0, 273.6, "einde: resultaat, rustig, handen omlaag"),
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
