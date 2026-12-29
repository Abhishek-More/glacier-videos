---
name: daily-videos
description: Make and schedule Crux Lab, Paddle IQ and Glow Theory videos end to end - pick topics from past results, write, record, animate, render, check and publish. Use when asked for tomorrow's videos, new videos for a channel, or to schedule finished takes.
---

`README.md` explains each command. This is the routine around them. Run commands in bash from the repo root after `source tools/lib.sh`.

## The day's posts

A normal day is three videos per channel, nine in all, each on YouTube and Facebook. Times are US Eastern; use the right offset for the date (`-05:00` in winter, `-04:00` in summer).

| Channel | `niche` | Times |
|---|---|---|
| Crux Lab | `bouldering` | 08:00, 12:00, 18:00 |
| Glow Theory | `beauty` | 09:00, 12:00, 17:00 |
| Paddle IQ | `pickleball` | 09:30, 14:30, 19:00 |

`publish` makes posts public at their time. Only run it when the user asked for videos to be scheduled or published.

## 1. Check, then choose

1. Run `bash tools/doctor.sh`. Stop on anything missing. Nine videos use about 780 ElevenLabs credits.
2. Run `stats`. Find the slots that are already taken, and the best and worst videos for each channel. Judge each platform on its own, and don't judge videos less than two days old.
3. Look at the contact sheets of the winners. Copy their format and animation, not their topic or wording: some older ones swear.
4. Pick topics no earlier title covers: check `stats`, `takes/topics.md` and `find takes -name script.json -exec jq -r .title {} +`.
5. Find a source for every tip before writing. For Glow Theory use dermatology bodies or medical sites, keep words like "can" and "may", and promise no cures.

What the winners shared, as of December 29, 2026. Check it against `stats`:

- **Paddle IQ:** contradict common advice in the first line, show it with red and green court or drawn ball paths, end on a question to the viewer. See `references/paddle-{poach,drive}.jpg`, from `takes/paddle-iq/{poach,drive}`.
- **Crux Lab:** footwork. Show the mistake, point at the cause, show the fix. See `references/crux-{high-foothold,heel-hook,blank-wall}.jpg`, and `references/crux-current-look.jpg` for how takes look now (`takes/crux-dec29/hip`).
- **Glow Theory:** one exaggerated problem from an everyday habit, and props with faces or big labels. Ends on the wave and "Follow for more tips about skincare." See `references/glow-{lips,shave,seven}.jpg`, from `takes/glow/{lips,shave,seven}`.
- Cutting faster didn't help. The opening picture and clear visuals did.

## 2. Write and record

Follow the `scriptwriter` skill (`.agents/skills/scriptwriter/SKILL.md`). Set up the folders as in the README, with `crux_batch` for a new Crux Lab day. Reread each script for mistakes before `pnpm voice`, because each recording costs credits.

## 3. Animate

Each take gets its own `animate.py`, written for its script. If you can run subagents, give each take to one of them, all at once, with the brief below. Otherwise do them in turn. Look at every storyboard yourself before rendering, and send back anything unclear.

### Brief for one take

Give it the take's folder, the winning takes to study, the newest takes on that channel for code, and shot-by-shot staging: what frame zero shows, what each spoken beat shows, and the last shot. Include these rules:

**Work**
- Write `animate.py`, and add only this take's titles, drawings and sounds to the shared `finish.py` with small edits. Others are editing that file too: never rewrite, reformat or restore it.
- Don't change `script.json`, `voice.wav`, `words.json`, other takes, `common.py`, `blender/` or `tools/`. Take-specific props go in `animate.py`.
- Loop: `bake $T proof && board $T`, `finish $T proof`, look at the images, fix. Then `bake $T master && audit $T`.
- Don't run `render`, `produce`, `finish $T encode`, `verify`, `pnpm voice` or `publish`, or change git. Finish with `audit` passing, `frames/` deleted and no scratch files.
- If the staging conflicts with the narration, the narration wins.
- Report the `audit` output, the frame count, the path of the final `storyboard.jpg`, and anything not quite right.

**Picture**
- Frame zero shows the problem already happening, clear with no text or sound. No setup, idle pose or fade-in.
- Every spoken beat gets its own picture. Cut on the word, about one shot every one to two seconds.
- The picture must teach: a viewer could copy it. Get contact points, left and right, and directions correct.
- Exactly one shot moves the camera; `audit` checks. Bodies never freeze, and no two frames in a row are identical.
- Never circle things. Use framing, color, arrows, lines, labels or marks on the floor.
- Captions sit at y 1256 to 1378 of 1920, and the logo and title at y 90 to 280. Keep the subject out of both and inside the frame. App buttons cover the right 120 px below y 900.
- Nothing passes through anything else, hands stay on arms, nothing important is cut off, and no text is misspelled.
- Titles are short, upper case, plain and factual. No swearing, slang, insults or mocking.

**Crux Lab:** planted hands and feet don't slip. In the rig, `HANDS` and `FEET` index 0 is left and 1 is right; confirm it in the picture.

**Paddle IQ:** you wear blue with a lime band, your partner is green, and opponents are coral and amber. Every ball path is a real `Flight` (`hit`, `aimed`, `bounce`, `climb`), and only a stroke changes it. The ball never passes through a body. No volleys with a foot in the kitchen or on its line.

**Glow Theory:** tag new props with `solid()`. Skin problems are cartoonish, never gory.

## 4. Render and check

`produce <take>...` as each master is ready. Renders queue up one at a time, so you can start several. They take minutes each: run them in the background.

For each `GOOD` take, open `sheet.jpg` and check that the captions are readable, the subject is visible, and every picture matches its words. A failed take doesn't hold up the others.

## 5. Schedule and report

1. `publish <take under takes/>=<time>...`, for example `publish crux-dec30/legs=2026-12-30T08:00:00-05:00`.
2. Run `stats` and confirm every slot shows twice, on YouTube and Facebook, with no error.
3. Tell the user each time, channel and title with a link to the video (the `path` in the take's `media.json`), anything that failed, and that nobody has listened to the audio yet.
