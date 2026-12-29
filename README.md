# Glacier videos

Makes the short videos for Crux Lab (climbing), Paddle IQ (pickleball) and Glow Theory (skin care), and queues them on YouTube and Facebook. It runs on a Mac, by hand or by a coding agent. Nothing here runs on a schedule.

- [Set up a new Mac](#set-up-a-new-mac)
- [Make a video](#make-a-video)
- [Post it](#post-it)
- [How it works](#how-it-works)
- [When something fails](#when-something-fails)

**Using a coding agent?** Open it in this folder and ask for tomorrow's videos. `AGENTS.md` points it to `.agents/skills/daily-videos/SKILL.md`, which has the whole routine: picking topics, writing, animating, checking, posting times and house rules. Read that file too if you're making videos yourself.

## Set up a new Mac

You need a Mac with Apple silicon. Fonts, video encoding and the render script are all macOS only.

1. Install [Blender 5.1.0](https://download.blender.org/release/Blender5.1/blender-5.1.0-macos-arm64.dmg) in `/Applications`. Use exactly this version, because others can change the picture.
2. Install Node 24, then the rest:

   ```sh
   brew install uv ffmpeg jq imagemagick gh
   npm i -g pnpm@9.15.9 @anthropic-ai/claude-code
   claude auth login          # a claude.ai plan; the final quality check uses it
   ```

3. Get the code. This repo is private, so ask for access first:

   ```sh
   gh auth login
   gh repo clone Abhishek-More/glacier-videos && cd glacier-videos
   pnpm install
   cp .env.example .env       # then add the ElevenLabs key
   ```

   The ElevenLabs account needs a paid plan, for the commercial license. The voice is Sawyer, from their Voice Library.

4. To post videos and see their results, you also need [glacier](https://github.com/Abhishek-More/glacier) in the same parent folder:

   ```sh
   (cd .. && gh repo clone Abhishek-More/glacier && cd glacier && pnpm install)
   ```

   Then fill in the database and Cloudflare lines in this repo's `.env`. The owner has the values. They can change the live channels, so share them through a password manager, never in git or chat. Skip this step if you only make videos.

5. Check everything:

   ```sh
   bash tools/doctor.sh
   ```

   It lists what's missing and how to fix it. It changes nothing and spends no credits.

`.env` and `video.mp4` files aren't in git. When you move to a new Mac, copy `.env` yourself, along with any finished videos you want to keep.

## Make a video

One video is one folder, called a take. Run these in **bash**, not zsh, from the repo root:

```sh
bash
source tools/lib.sh
T=takes/glow/example
```

1. **Folder.** Make the take folder where its channel keeps them:

   | Channel | Folder | Shared files in that folder |
   |---|---|---|
   | Crux Lab | `takes/crux-<date>/<name>` | `common.py`, `finish.py`, copied for each day with `crux_batch takes/crux-dec31 takes/crux-dec30` |
   | Glow Theory | `takes/glow/<name>` | `common.py`, `finish.py` |
   | Paddle IQ | `takes/paddle-iq/debate/<name>` | `common.py`, `paths.py`, `finish.py` |

   Names must be new and lower case. `finish.py` uses them to find each take's titles and sounds.

2. **Script.** Write `$T/script.json`. Copy the shape from a recent take. `lib/script.ts` has the rules, and `.agents/skills/scriptwriter/SKILL.md` has the style.
3. **Voice.** `pnpm voice $T` checks the script and records it. It costs about 85 ElevenLabs credits.
4. **Animation.** Write `$T/animate.py`, and add the take's titles, drawings and sounds to the shared `finish.py`. Shots start on word numbers from `words.json`, so record the voice first.
5. **Look.**

   ```sh
   bake $T proof && board $T            # a few rough poses, in board.jpg
   finish $T proof                      # the same with captions, in storyboard.jpg
   ```

   Repeat 4 and 5 until every picture matches its words.
6. **Bake and check every frame.** `bake $T master && audit $T`
7. **Render and finish.** `produce $T` renders, adds captions and sound, runs the quality check and makes `sheet.jpg`. It ends in `GOOD` or `FAILED`. You can pass several takes.
8. **Watch `$T/video.mp4` with the sound on.** Nothing here checks how the voice sounds or whether the tip is right.

To check a new Mac without spending credits, remake a finished take and compare it with the posted video:

```sh
T=takes/crux-dec30/legs; bake $T master && produce $T
```

## Post it

```sh
publish glow/example=2026-12-31T09:00:00-05:00
stats
```

`publish` queues the video **publicly** on YouTube and Facebook at that time, and adds it to Glacier's Video library. You can pass several. It refuses a time in the past, a title that's already queued or posted, or a time the channel is already using. To change or cancel a post, use Glacier's Publishing page. `publish` with nothing after it only updates the library.

`stats` lists every video's results by channel, then what's queued. It reads only.

Glacier deletes its copy of a video 2 days after it posts, so keep the `video.mp4` files you want.

## How it works

| Step | Command | Reads | Writes |
|---|---|---|---|
| Voice | `pnpm voice` | `script.json` | `original/`, `voice.wav` (15% faster), `words.json`, `usage.json` |
| Bake | `bake` | `words.json`, `animate.py`, `common.py`, `blender/` | `<name>.blend`, `tracks.json`, `samples.json` |
| Check poses | `audit` | `<name>.blend`, `tracks.json` | |
| Render | `render` | `<name>.blend` | `frames/` |
| Captions, titles, sound | `finish` | `frames/`, `tracks.json`, `voice.wav`, `finish.py` | `video.mp4`, `.srt`, `mix.wav` |
| Quality check | `verify` | `video.mp4` | |
| Contact sheet | `sheet` | `video.mp4` | `sheet.jpg` |
| Post | `publish` | `video.mp4`, `script.json` | `media.json`, Glacier's database |

- `blender/`: the characters, climbing wall, court, bathroom and animation helpers
- `takes/`: one folder per video. Takes up to December 30, 2026 use the older voice, in `Brian/`
- `tools/lib.sh`: every command above, each with a short comment
- `lib/`: voice, script checks and the final quality check
- `scripts/`, `takes/voice-tests/`: older scripts and voice samples, kept for reference

Every Crux Lab take opens `takes/crux-sloper-motion/sloper.blend`, and Paddle IQ takes use `takes/paddle-iq/jan-rules/props.py`. Don't delete either. `audit` checks reach, contacts and ball flight. For Glow Theory it also fails if anything tagged with `solid()` passes through something else, so tag new props.

Older Paddle IQ takes that end on a shared sign-off also need the frames from `takes/paddle-iq/rules-24/outro/Follow.blend`. New ones don't.

**What stays the same on another Mac:** the scripts, the voice settings, the fonts and every pose. A new recording of the same script differs slightly each time, and another graphics chip can change some pixels by an amount you won't see.

## When something fails

- **Anything about setup:** run `bash tools/doctor.sh`.
- **`bake` fails:** it prints the end of `$T/proof.log` or `$T/master.log`. An assertion there names the frame and the problem.
- **`render` stops:** it pauses while the Mac is hot, and quits below 25% battery. Plug in and run `produce $T` again; it carries on where it stopped. The reason is in `$T/render.log`.
- **`produce` waits forever:** another render is running, or one crashed. If no Blender is running, `rmdir /tmp/glacier-videos-render.lock`.
- **The quality check rejects it:** the message says which frame and why. Fix it, bake the master again and run `produce`.
- **`Already recorded`:** you've paid for this voice. Delete `voice.wav` only if the script changed.
- **Out of credits:** add some in ElevenLabs. Don't set `VOICE_PROVIDER=local` for a real video: it's a different voice.
