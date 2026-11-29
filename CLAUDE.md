# AI Video Editor

This folder is an AI video editor. You (Claude) edit videos by conversation: the user
drops raw footage in, describes what they want, and you produce the finished video.

The repo also holds unrelated HTML pages at the root (brand kits, itineraries, trainers).
Leave them alone unless asked. Brand kits such as `skindecide-brandkit-v2.html`,
`hairdecide-brandkit.html` and `babydecide-brandkit*.html` are useful **style references**
(colours, fonts) for captions, title cards and animations.

## Start of every session

The cloud container is fresh each time, so check the tools before editing:

```bash
bash setup.sh   # installs anything missing, prints versions; safe to re-run
```

## Toolchain

| Tool | Use it for | Notes |
|---|---|---|
| **ffmpeg / ffprobe** | Cutting, joining, encoding, audio, burning subtitles, probing media | Everything ends up going through ffmpeg |
| **faster-whisper** | Local speech-to-text with word timestamps | No API key needed. Models download from Hugging Face on first use |
| **OpenCV** (`cv2`, 4.x) | Frame analysis: scene and motion detection, face detection/tracking for reframing (e.g. 16:9 → 9:16), picking thumbnails | Pinned `<5` because 5.x removed `CascadeClassifier` |
| **HyperFrames** (`hyperframes` CLI) | Motion graphics built in HTML/CSS/GSAP and rendered to MP4/WebM: title cards, lower thirds, kinetic text, animated overlays | `hyperframes init <dir> --example blank --non-interactive --skip-skills`, then `hyperframes render <dir> -o out.mp4` |
| **video-use skill** | The editing workflow (`.claude/skills/video-use/`) | **Read its `SKILL.md` before any editing task** |

## How to edit: use the video-use skill

For any editing request, load the `video-use` skill and follow its process:
inventory → ask → **confirm the plan with the user** → execute → self-check → iterate.
Its helpers live in `.claude/skills/video-use/helpers/`:

- `transcribe_local.py <dir>` transcribes with faster-whisper. **Use this by default**, not
  `transcribe.py` or `transcribe_batch.py`, which need a paid ElevenLabs key. Options:
  `--model small` (default) / `medium` / `large-v3` for harder audio; `--language nl|en|tr`;
  `--vocab "SkinDecide, HairDecide, BabyDecide"` so brand names are spelled right (always
  pass this for brand content).
- `pack_transcripts.py --edit-dir <dir>/edit` builds `takes_packed.md`, the main
  transcript to read.
- `timeline_view.py <video> <start> <end>` makes a filmstrip and waveform PNG for checking cut points.
- `render.py <edl.json> -o <out> [--draft|--preview] [--build-subtitles]` does the cuts,
  grade, overlays and subtitles.
- `grade.py` applies colour grade presets (`--list-presets`).

**House text style (v2, from `video/references/tekst/`): `tools/house_style.py`.** Use it for
all captions and titles:
- `render <video> -o out.mp4 --transcript words.json [--fix "fout=goed"]`: one-word captions,
  thin italic serif (Instrument Serif), cream, chest height. Long words shrink to fit.
- `--title "small|BIG/two lines|subtitle" --title-at 0 --title-dur 2.6`: typed small line
  with a cursor, then a big butter-yellow rounded line (Nunito Black) with a pixel glitch in and out.
  `--title-y` = small line height (just under the chin in the opening shot). For "blowout of
  the day": `--static-small --small-serif --title-gap 135` (only the big line moves).
- `--chapter "label@start-end"`: big italic label stays up, spoken words go small under it.
- `--silent` for music-only videos (the user adds music in the app). `--debug` prints
  which fonts libass picked; check it, because a missing font fails silently.
No product tag under captions (the user doesn't want it). `tools/style_captions.py` is the
old v1 style. Even for videos that are already cut, always review the edit (silences, slow
parts, lines that add nothing) and propose trims first.

Local transcription has limits: it can't tell speakers apart, it doesn't tag laughter or
other sounds, and Whisper sometimes drops "um"/"uh". Check the transcript and use
`timeline_view` at the cuts that matter.

## Folders

```
video/
├── footage/<project>/   ← raw clips go here, one folder per project (never modify)
│   └── edit/            ← all working files for that project (skill's convention)
│       ├── takes_packed.md, edl.json, master.srt, project.md
│       └── final.mp4
├── references/<theme>/  ← reference videos, screenshots and notes.md on what to copy from them
└── exports/             ← finished videos the user wants to keep
```

Video files and working files are **git-ignored** because they are too large. Only
`project.md` (the edit log) and `edl.json` (the edit decisions) are small enough to commit,
and committing them lets an edit be re-rendered later. Tell the user when finished videos
live only in this container: it gets wiped, so they need to download them.

## House rules

- **Never change the picture itself (the user's hard rule).** Only cut, reorder, trim and
  put text on top. No colour grading (`grade.py`/`--grade` stay off), no filters, no crops,
  zooms, reframing, collages, split screens or speed effects. Keep the source resolution and
  aspect ratio, and copy the colour metadata (bt709/tv). Check the output with `ffprobe`
  (color_space must not be `unknown`) and compare a frame's mean RGB with the source.

- **Check `video/references/` first.** Before proposing a plan, read the relevant `notes.md`
  and look at the references (use `timeline_view` or sample frames for videos), and match
  their pacing, caption style and look unless the user says otherwise.
- **Plan before cutting.** Describe the plan in plain language and wait for the user to agree
  (skill rule 11).
- **Check your own output before showing it.** Run `ffprobe` on the duration, look at frames at
  each cut with `timeline_view`, and measure loudness with `ffmpeg -af ebur128`. You can't hear
  the audio, so report the numbers instead of saying it sounds good.
- **Formats:** ask which platform the video is for. Defaults: Reels/TikTok/Shorts are
  1080×1920 @30; YouTube is 1920×1080; feed posts are 1080×1080 or 1080×1350.
- **Brand graphics:** take colours and fonts from the brand-kit HTML for the brand in
  question. Check that web fonts actually loaded before rendering, because a failed font
  silently falls back to another one.
- Many of the user's projects are in **Dutch or Turkish**. Pass `--language` when you know it;
  auto-detect can misfire on short clips.
- Use `--draft` renders while iterating and switch to full quality for the final render.
- Don't re-transcribe a source that already has a transcript in `edit/transcripts/`.

## Export quality (measured 2026-11-29)

Sharpness is lost in encoding, not in the picture: v3 at CRF 20 kept ~40% of the source's
fine detail. Without touching the picture:
- Cut shots from the 4K source with `scale=1080:1920:flags=lanczos+accurate_rnd+full_chroma_int`
  and save the intermediate clips at `-crf 10 -preset slow` (near-lossless).
- Final render with `tools/house_style.py`: defaults `--crf 16 --preset slow` keep ~95% of the
  detail (Laplacian variance vs a lossless 1080p downscale of the source). Don't go above 16 to
  save space. Never sharpen: that changes the picture.
- **Delivery through the chat:** files over ~100 MB may fail to download on the user's phone.
  Make the deliverable ~60 MB: at that size 30fps CRF 19 kept 87% of the detail against 66% for
  60fps CRF 19 (same file size), so deliver 30fps unless the user asks for 60.

## Large uploads (Google Drive)

Videos too big for the chat come in as Google Drive links shared as "anyone with the link".
Take the file ID from the link (`/file/d/<ID>/`) and download with curl (gdown is blocked:
it goes through `*.googleusercontent.com` hosts that the network does not allow):
`curl -sL -o video/footage/<project>/raw.mp4 "https://drive.usercontent.google.com/download?id=<ID>&export=download&confirm=t"`.
Check the result with `file` and `ffprobe`. If you get a small HTML file instead of video, sharing
is not public: ask the user to set it to "Iedereen met de link". Folder links don't work
this way, so ask for links to the individual files.

## Network note (cloud sessions)

faster-whisper downloads models from Hugging Face. This repo's cloud environment
("skindecide") allows those hosts, plus Google Drive for large uploads. If a model download fails with a proxy 403, the session
is probably running on a different environment.
