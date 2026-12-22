---
name: mkda-editing
description: Edits your video in CapCut or another editor by driving the computer: cuts, audio, music, colour layers, short captions. Learns your corrections. Use for video editing.
license: Apache-2.0
---

# mkda-editing

Claude opens the editor you already use (CapCut today) and edits like you would: cuts silences and repeated takes, balances the audio, adds music, colour-grades on separate layers, writes the captions and exports. Everything stays in your project, so you can touch it up by hand.

Work and reply in the user's language.

**Read first, every time:** [references/learning.md](references/learning.md) (the user's layer, which wins over everything here) and [references/basics.md](references/basics.md). The user's rules for this skill are in `~/MKDA/rules/editing.md`. When you reach the editor, read [references/capcut.md](references/capcut.md).

Paths such as `scripts/silence.py` are relative to this skill's folder; run them with that folder's absolute path.

## Progress

List the phases at the start (material, plan, editor, edit, check, export). After each, one line with a bar: `▓▓▓░░░ 3/6 · Cuts done, now audio`.

## 1. Material

Ask where the footage is and where the export goes, in one question. If the project is already prepared in the editor, work inside it and do not reorganise it. Never move, rename or delete the user's originals. B-roll only from the user's or the client's own footage.

## 2. Plan, then a yes

Look at the footage, work out what the video is for (talking head, hotel or product B-roll, interview, ad), the audience and the platform. Before choosing a clip that shows screens or papers, zoom in at full resolution: prices, phone numbers or names of other people mean another clip, a tighter crop or a blur. Read the profile and the client file. Propose a short plan: length, formats, which takes you keep, rhythm of cuts and zooms, music, colour, caption style. **Wait for a yes.** After it, work to the end without stopping, except for the export.

## 3. Take control of the editor

Put a first rough timeline in the editor early, then refine it: the user should see the video grow, not wait in front of an empty project.

Use the computer-use tools in the background so the user can keep working. Look at the screen first, then read [references/capcut.md](references/capcut.md). Read the **whole timeline track by track** before adding anything and remove duplicates (a title already there, two filters, two music tracks).

## 4. Edit

1. Cuts first, always: repeated takes (keep the last good one), false starts, silences. Find them with `scripts/silence.py` and a transcript, then check each cut on the timecode.
2. Audio: clean voice, then levels from [references/basics.md](references/basics.md). Never push the voice to the maximum; check clipping. Several recordings of the same text: compare their quality before choosing.
3. Music that fits the video, under the voice, with a fade out.
4. Colour: **one adjustment layer per correction**, each as long as the video. Read the scopes before and after every change.
5. Captions: generate, correct the words, then punctuate from the tone of the voice with `scripts/tone.py`.
6. Zooms, B-roll, titles, sound effects as the plan says.

Select clips of the same kind **together** and change them as a batch.

## 5. Check

Listen to every cut. Captions: right words, accents, inside the safe area. Music never above the voice. Read the timeline again for duplicates and leftovers (disabled layers are deleted, not kept).

Final checklist: no shot used twice; every track read once more (no duplicate, no disabled layer, all tracks unlocked, no clip split by mistake); captions read one by one; audio peaks measured on the sources (`ffmpeg -af volumedetect`) with the gain you set, so nothing clips and the voice is not too quiet; cuts and caption breaks watched in the preview.

Then one message: what was done, the length, what was not checked. **Ask before exporting.**

## 6. Export

Only after a yes, in the folder the user chose: `<client>_<topic>_<format>_<YYYYMMDD>.mp4`, highest quality the project allows, the frame rate of the footage. Never overwrite.

Then `python3 scripts/check_export.py <export> --source <original clip> --length 30-60`: fix what is WRONG, judge what says LOOK, and show the result.
