"""blowout of the day part 1 (video10): ~20s silent cut, picture untouched (only cut + downscale 4K->1080)."""
import json, os, subprocess
SRC = "raw.mp4"
SHOTS = [  # v6 (meer inrol-shots; einde = achterhoofd vol rollers)
    (757.5, 758.3, "opening: achterkant vol rollers, geen gezicht (titel)"),
    (175.2, 176.2, "krul van de airwrap"),
    (360.8, 361.8, "airwrap lok"),
    (370.5, 371.6, "lok in roze roller"),
    (433.0, 434.1, "roller bij oor indraaien"),
    (438.0, 439.0, "roller bij slaap indraaien"),
    (497.4, 498.4, "roller achter oor indraaien"),
    (523.2, 524.2, "airwrap bovenop"),
    (538.7, 539.7, "lok in roller"),
    (563.2, 564.2, "airwrap over de bovenkant"),
    (576.6, 577.7, "lok in paarse roller"),
    (584.2, 585.3, "paarse roller bij gezicht indraaien"),
    (706.2, 707.2, "airwrap pony"),
    (727.4, 728.5, "pony in roller"),
    (731.4, 732.5, "bovenste roller vastzetten"),
    (735.2, 736.2, "roller bovenop vastzetten"),
    (760.0, 761.8, "einde: achterhoofd vol rollers, dichtbij"),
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
