"""blowout of the day (video8): ~20s silent cut, picture untouched (only cut + downscale 4K->1080)."""
import json, os, subprocess
SRC = "raw.mp4"
SHOTS = [  # v1 (formule: opening achterkant zonder gezicht)
    (3.6, 4.8, "opening: achterkant pincurls + gouden klemmen, geen gezicht (titel)"),
    (21.0, 22.4, "pin eruit, lange krul springt naar beneden"),
    (47.0, 48.3, "pin eruit, spiraalkrul komt vrij"),
    (50.3, 51.3, "spiraalkrullen hangen los"),
    (79.6, 80.6, "bovenkant: pin eruit, krul bovenop valt"),
    (90.0, 91.3, "alle krullen (glorie-shot)"),
    (106.0, 107.4, "achterkant krullen, mooi in het midden"),
    (146.0, 147.4, "volume, grote krullen"),
    (157.6, 159.2, "achterkant blowout, gecentreerd"),
    (264.0, 266.6, "eindresultaat: haar af, lach"),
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
