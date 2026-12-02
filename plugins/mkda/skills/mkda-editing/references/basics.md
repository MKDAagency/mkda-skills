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
- Music about 13 dB under the voice (around -15 dB of gain), fade out 2 s. If words blur, lower it more: music dense in the same frequencies as the voice hides consonants.
- Delivery loudness for social video is about -14 LUFS (peak and LUFS are different measures). If the editor has no meter, compare with a finished video you like.
- Ducking (music drops under the voice): 6-12 dB, attack 30-80 ms, release 250-700 ms. Without it, keep the music steady and low. Clean the voice track first.
- Voice isolation and a vocal filter before levels; the loudest track must be the speech.

## Colour grading

- Correct first, then give a look. Exposure and white balance before colour.
- **One adjustment layer per correction**, each as long as the video: for example mask and vignette, basic colour, exposure, detail, and one layer for each colour you pick with the eyedropper (skin, clothing, brand colour).
- Read the scopes before and after every change: waveform for brightness, RGB parade for balance (the three columns level on neutrals), vectorscope for colour (skin sits near the skin-tone line). Scopes inform, your eye decides.
- **Skin always in range**: brightest part of the face near 70% on the waveform, colour on the skin-tone line. Never over-saturated; the result must look natural.
- Match the look the user already publishes. Ask for reference videos or measure them, and compare your frame to theirs (average brightness, saturation) instead of trusting old numbers.
- Social platforms compress: a little clarity (about 20) and sharpness (about 10) on the last layer.

## Movement

- Slow keyframes on the scale of each video clip give life to talking-head footage: start a clip at 105% and end it at 115%, the next one starts at 115% and ends at 105%, and so on. Cuts stay smooth because each clip starts at the scale the previous one ended. Never go under 100%. Take care with 4K footage on a 4K timeline: 115% costs sharpness.

## Captions

- Always capitals, short, centred, never a paragraph. Break a long sentence into pieces of a few words, so the viewer reads little and still sees something moving.
- Correct what the transcript got wrong: names, accents, apostrophes. A repeated or abandoned take is cut from the video, not captioned.
- No full stop at the end of a statement. A question mark only on real questions, decided from the **tone of the voice** with `scripts/tone.py`: a rising voice is a question; a falling voice is a statement even if the words look like a question; an order ("divide the kilometres") is never a question.
- Use the user's own caption preset if they have one; otherwise propose a style from the brand.
- Safe area: nothing under the platform's buttons.

## Learn

Every correction becomes a rule, in the same turn, as described in [learning.md](learning.md). Every mistake you make or find (wrong click, tool that did not respond, value to fix) is written down with its cause and the rule that prevents it. When the user edits the project after you, read what they changed (levels, captions, layers) and propose the rule it suggests.
