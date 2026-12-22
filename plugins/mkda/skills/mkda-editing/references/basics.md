# MKDA basics for video editing

The user's layer wins over this page.

## Order of work

1. **Cuts first**, always. Repeated takes: keep the last good one. Remove false starts and silences. Keep a breath (about 0.12 s) before and after each phrase; never cut inside a word.
2. Audio. 3. Music. 4. Colour. 5. Captions. 6. Zooms, B-roll, titles, sound effects.
3. Read the whole timeline before adding anything: no duplicate titles, filters, captions or music. Delete what is disabled instead of leaving it.
4. Select clips of the same kind together and edit them as a batch.

## Audio levels

- Peaks of the finished mix under -6 dB; never let it clip. Louder is not better: balance voice, music and effects.
- Start with the voice around -2 dB of gain on the clip, then check the peaks. If a clip clips, lower that clip only. **Never set the voice to the maximum.**
- A different track for each video of the same client, and no silent or quiet intro: cut it so the music is full from 0:00.
- Music 13-14 dB under the voice, fade out 2 s (often around -15 dB of gain). Measure it in LUFS, voice against music, stretch by stretch: 8-9 dB is not enough. If words blur, lower it more: music dense in the same frequencies as the voice hides consonants.
- Delivery loudness for social video is about -14 LUFS (peak and LUFS are different measures). If the editor has no meter, compare with a finished video you like.
- Ducking (music drops under the voice): 6-12 dB, attack 30-80 ms, release 250-700 ms. Without it, keep the music steady and low. Clean the voice track first.
- Voice isolation and a vocal filter before levels; the loudest track must be the speech.

- Several recordings of the same text: measure the background noise of each (`ffmpeg -af astats`, Noise floor) and listen to a sample. Above about -45 dB, use a cleaner one if it exists; loudness alone does not tell. After changing the voice, realign the captions.

## Shots

- **No shot twice in the same video**, not even from two files with the same framing. Not enough material: make the neighbouring clips longer, use tight crops of photos with a slow movement, blur screens and papers to save a discarded clip.
- Never show other people's data: read every screen and paper in the frame at full resolution, small previews hide it.

## Colour grading

- Check the clip's picture profile first. A conversion LUT is only for Log footage (S-Log, C-Log, V-Log); on a ready-to-view profile it ruins the picture.
- The look follows the video: natural for companies and talking heads, more cinematic (firm contrast, cool shadows, true warm skin) for emotional films, hotels and events. The client file wins.

- A duplicated project that already carries adjustment layers keeps its grade: only stretch the layers to the new length. Grade from scratch only on an empty project.
- Correct first, then give a look. Exposure and white balance before colour.
- **One adjustment layer per correction**, each as long as the video: for example mask and vignette, basic colour, exposure, detail, and one layer for each colour you pick with the eyedropper (skin, clothing, brand colour).
- Read the scopes before and after every change: waveform for brightness, RGB parade for balance (the three columns level on neutrals), vectorscope for colour (skin sits near the skin-tone line). Scopes inform, your eye decides.
- **Skin always in range**: brightest part of the face near 70% on the waveform, colour on the skin-tone line. Never over-saturated; the result must look natural.
- Match the look the user already publishes. Ask for reference videos or measure them, and compare your frame to theirs (average brightness, saturation) instead of trusting old numbers.
- Mask to guide the eye: two soft bands (top and bottom in 16:9, left and right in 9:16) with light negative exposure (about -7). Stronger darkening crushes the blacks.
- Social platforms compress: a little clarity (about 20) and sharpness (about 10) on the last layer.

## Movement

- Slow scale keyframes give life to talking-head footage, on **every other clip**: the 1st, 3rd, 5th… clip goes from 105% to 115%, the clips in between stay at 100%. Put the first keyframe on the clip's first frame and the last one on its last frame: if it lands on the next clip's first frame, the scale bounces. Never go under 100%. Take care with 4K footage on a 4K timeline: 115% costs sharpness.

## Captions

- Always capitals, centred, **pieces of 2-4 words** (about 28 characters at most), never word by word and never a paragraph: the viewer reads little and still sees something moving. Break after a subject or phrase; never split an article from its noun or a preposition from its noun. The question mark goes on the piece that ends the question.
- Check captions twice: each line against a transcript of the cut footage (stray numbers, words never said, names and web addresses), then a full reread for question marks.
- Correct what the transcript got wrong: names, accents, apostrophes. A repeated or abandoned take is cut from the video, not captioned.
- No full stop at the end of a statement. A question mark only on real questions, decided from the **tone of the voice** with `scripts/tone.py`: a rising voice is a question; a falling voice is a statement even if the words look like a question; an order ("divide the kilometres") is never a question.
- Use the user's own caption preset if they have one; otherwise propose a style from the brand.
- Safe area: nothing under the platform's buttons.

## Learn

Every correction becomes a rule, in the same turn, as described in [learning.md](learning.md). Every mistake you make or find (wrong click, tool that did not respond, value to fix) is written down with its cause and the rule that prevents it. When the user edits the project after you, read what they changed (levels, captions, layers) and propose the rule it suggests.
