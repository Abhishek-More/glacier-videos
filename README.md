# Glacier videos

Makes the Crux Lab (climbing) and Paddle IQ (pickleball) videos on this Mac. Nothing here runs on a schedule or posts anything.

- `blender/`: the characters, climbing wall, court and animation helpers
- `takes/`: one folder per video, with its script, voice, animation and Blender file
- `tools/`: the commands below
- `lib/`: voice, script checks and the final quality check
- `scripts/`: older climbing scripts, kept for reference

## Setup

Needs Blender 5.1 in `/Applications`, Node 24, `pnpm`, `uv`, `ffmpeg`, `jq`, ImageMagick and a logged-in Claude Code. Run `pnpm install`, then copy `.env.example` to `.env` and add the ElevenLabs key.

## Make a video

Copy the closest recent take in `takes/` and write its `script.json`. Then, in bash:

```sh
source tools/lib.sh
T=takes/crux-dec26/tag
pnpm voice $T                          # uses ElevenLabs credits
bake $T proof && board $T              # quick look: board.jpg
rm -rf $T/frames
bake $T master && audit $T && render $T
finish $T encode && verify $T && sheet $T
```

Upload the finished `video.mp4` in Glacier's Compose page.

Frames and finished MP4s are not in git. For Paddle IQ, start from `takes/paddle-iq/debate`: `common.py` has the court, players and ball helpers, and the takes have no spoken sign-off. Older takes that end on the shared sign-off also need the frames from `takes/paddle-iq/rules-24/outro/Follow.blend`.
