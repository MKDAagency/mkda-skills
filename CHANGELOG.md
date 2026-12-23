# Changelog

## 1.6.0

New skill: mkda-realtime. Film a few clips while you work and get back one clean 9:16 story, ready to post. It looks at every clip, keeps the good moments, evens the volume, converts phone HDR and hands you the file, with no editing app. It recognises four kinds of footage (talking to the camera, UGC, interview, B-roll) and gives each its own rhythm: silences cut over 0.3 or 0.6 seconds, a slow zoom on one clip out of two, or no movement at all.

## 1.5.0

All five skills updated with what we learned by using them.

- mkda-call: the minutes are a 16:9 PDF to read on screen like a deck, with your logo and the client's on every page; long parts continue on a new page. The decisions also go in the client's file.
- mkda-proposals: prices come at the end, after a summary readable in 10 seconds; a page on what the client spends each month; a closing page; the client's story and numbers with their sources. The check stops prices that appear too early.
- mkda-script: hooks of 10 words at most (`hook_max_words` in your profile changes it), one effect and one idea for each script, sources with the date they were read. Scripts saved with an older version need the new `effect` and `line` fields to pass the check.
- mkda-editing: no shot twice in a video, screens checked for private data, best recording chosen by background noise, music 13-14 dB under the voice, LUTs only on Log footage, the right CapCut layout first, a new check of the finished export.
- mkda-content: a language check before the preview, a mark out of 100, one sentence per line in captions, LinkedIn posts.

## 1.4.0

New skill: mkda-call. It joins your Google Meet call from Chrome in companion mode (no microphone, no speakers), reads the captions, gives quiet tips while you talk, and writes the minutes as a PDF, an editable document and Markdown: outcome, next steps, analysis (what went well, what to improve, buying signals, objections), what each person said and the transcript. From the phone it works from Meet's own notes or from a voice message. Tasks go to a connected CRM only after your yes.

## 1.3.0

mkda-content: reels are 15 seconds by default (up to 30 when asked) with full frames, gentle movement and no overlaps in transitions; the carousel cover is always a still image; research reads the best articles of the day from at least three sources and drops advice they disagree on; texts follow how people really ask about the topic; app screens are redrawn in HTML with made-up data instead of the user's recordings.

## 1.2.0

Storytelling in mkda-script, mkda-content and mkda-proposals, from a review of more than 120 sources (meta-analyses, platform guides, sales research, talks). A story card before writing (one line, effect, character, want and obstacle, spine), a storytelling check on every spoken script with more or less story by awareness level, story rules for carousels and reels, and proposals told as a story with the client as the hero. Shared page: `references/storytelling.md`.

## 1.1.3

mkda-editing: captions checked twice, caption text typed with full-screen control, scale keyframes in the background, an existing grade is kept in duplicated projects.

## 1.1.2

mkda-editing: capitals with one button on all captions, pasting a text preset onto captions, checking auto captions, reliable sliders, a new music track for each video.

## 1.1.1

mkda-editing: captions in pieces of 2-4 words instead of word by word, scale keyframes on every other clip, a default two-band mask. Old conflicting values removed.

## 1.1.0

New skill: mkda-editing. It edits your video in CapCut by driving the computer: cuts, audio levels, music, one colour layer per correction, and captions with question marks decided from the tone of the voice.

## 1.0.1

Clearer descriptions, a guide with pictures, and installation without the terminal.

## 1.0.0

First release: mkda-script, mkda-proposals, mkda-content.
