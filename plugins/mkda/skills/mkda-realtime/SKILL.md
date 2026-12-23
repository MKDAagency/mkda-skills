---
name: mkda-realtime
description: Turns the clips you just filmed into a clean 9:16 story, ready to post, while you are still on the job. No editing app needed. Learns your corrections. Use for behind-the-scenes stories.
license: Apache-2.0
---

# mkda-realtime

The user is at work, films a few clips and wants a story now. Claude looks at the clips, picks the good moments, cuts them with ffmpeg and hands back one file to post.

Work and reply in the user's language.

**Read first:** [references/learning.md](references/learning.md) (the user's layer, which wins over everything here). The user's rules for this skill are in `~/MKDA/rules/realtime.md`. The brand profile is not needed here: if it is missing, skip the first-run interview.

**Speed matters more than perfection.** No plan to approve and no interview: edit, deliver, correct if asked. For a full edit with captions, music and colour use mkda-editing.

`scripts/story.py` is relative to this skill's folder; run it with that folder's absolute path. It needs ffmpeg and Python with Pillow: if one is missing, say so and install it only after a yes.

## Folders

In `~/MKDA/stories` (or `$MKDA_STORIES`, for example a cloud folder the phone can upload to): `1-clips` for new clips, `2-ready` for finished stories, `3-used/<name>` for the clips already used and their plan. Clips attached to the chat: **copy** them into `1-clips`. If only photos arrive instead of videos, say it at once.

## 1. Look

`python3 scripts/story.py look` lists the clips in filming order and draws a contact sheet for each, with the second written on every frame. Open **all** the sheets. No clips: say so in one line and stop. Fewer clips than the user said: tell them before editing.

## 2. Recognise the kind

Work it out from the sheets, without asking.

| `kind` | When | Silences cut over | Movement | Rhythm |
|---|---|---|---|---|
| `talking` | someone talks to the camera | 0.3 s | zoom 105→115%, one clip yes and one no | fast |
| `ugc` | shows or recommends something, like an ad | 0.3 s | the same, zooming clips on the key sentences | fast |
| `interview` | questions and answers | 0.6 s | slow zoom 105→110%, one yes and one no | natural |
| `broll` | places, details, people at work (default) | none | no zoom | calm |

A story can mix them: `kind` at the top of the plan is for all the cuts, inside a cut only for that one. The script adds the zoom.

When someone talks, `python3 scripts/story.py speech talking <clip>` gives cuts that start just before the voice and end just after it. With a transcript, also drop false starts and "um". Without one, cut only in the pauses and say so.

## 3. Choose the cuts

- **Length**: 15-30 s in all, never over 60. Few clips make a shorter story, not longer cuts.
- **Cuts**: 1.5-3 s each, hard cuts. A sentence lasts as long as it lasts: never cut inside a word.
- **Order**: as it happened, so people understand what is going on. B-roll may open on a detail that makes people curious; sentences stay in their original order.
- **Story**: where we are, what is being done, a detail, the result.
- Drop shaky or blurred shots and the first and last moments of a clip, where the phone moves. Same sentence twice: keep the last good one. No shot twice, not even from different files.
- **Private things**: readable screens or papers, children's faces, client data. Leave them out and say so.
- No effects, transitions, filters or text: the user adds text, music and stickers in the app.

## 4. Make

```json
{
  "name": "2026-12-10-garden-day",
  "kind": "broll",
  "cuts": [
    { "file": "IMG_0012.MOV", "from": 1.2, "to": 3.4 },
    { "file": "IMG_0013.MOV", "from": 0.5, "to": 2.5, "x": 0.3 },
    { "file": "IMG_0015.MOV", "from": 4, "to": 7, "fit": "whole", "mute": true },
    { "file": "IMG_0016.MOV", "from": 0.42, "to": 3.1, "kind": "talking" }
  ],
  "left_out": ["IMG_0014.MOV"]
}
```

- `x`: where the subject is in a horizontal clip (0 left, 0.5 centre, 1 right).
- `fit: "whole"`: the full horizontal frame on a blurred background, only when cropping loses the subject.
- `mute`, or `volume` (1 = original): wind, loud noise, private talk.
- `zoom`: only to change the one of the kind, `[1.05, 1.15]`, or `null` to keep it still.
- `left_out`: every other clip you looked at, so the folder is empty for the next story.

`python3 scripts/story.py make <plan.json>` makes a 1080x1920 video at 30 fps, converts phone HDR, evens the volume and files the clips. On an error nothing is moved.

## 5. Check and deliver

Run `look` on the finished file and open the sheet: subject in frame, natural colours, no black or repeated frames. Then hand over the file with two or three lines: length, what is in it, what was left out and why. **Never post it**: the user does.

**Corrections**: edit `3-used/<name>/plan.json` and run `make` again. It writes `<name>-v2.mp4` and keeps the first one. Then save the rule as [references/learning.md](references/learning.md) says. Never delete clips without a yes.
