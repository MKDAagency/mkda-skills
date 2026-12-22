# The minutes file

`scripts/minutes.py` turns one JSON file into three files with the same name: a 16:9 PDF to read on screen like a deck, a `.doc.html` that Google Drive or Word open as an editable document, and Markdown.

```
python3 scripts/minutes.py data.json ~/MKDA/output/calls --lang en --brand "<brand>" --accent "<color_accent>" --second "<a second colour>" --logo "<logo_dark>"
```

Take `--brand`, `--accent` and `--logo` from `~/MKDA/profile.md`. The logo sits on the accent colour: use `logo_dark`, and leave `--logo` out if there is none (the brand name is written). The PDF needs Chrome or Chromium; without it, add `--no-pdf` and say so. Example data: [example.json](example.json).

| Key | What goes in it |
|---|---|
| `file` | `YYYY-MM-DD - <client> - <person>` |
| `title`, `title2` | the call in a few words, then who it was with |
| `subtitle` | one line of context |
| `parties` | `[user, other person]`: the first gets the accent colour, the second the other colour |
| `meta` | pairs `[label, value]`: date first, then time and length, who was there last. The first and the last are repeated on every page |
| `client`, `client_logo` | optional: the client's name and logo file (PNG, JPG or SVG; a relative path starts from the folder of `data.json`). It goes on a white plate; if the logo is white, add `"client_logo_light": true` |
| `outcome` | where things stand after the call, in one or two sentences |
| `steps` | `who`, `what`, `detail`, `due` |
| `analysis` | optional: `went_well`, `to_improve`, `buying_signals`, `objections`, short lists |
| `summary` | 2-4 short paragraphs |
| `voices` | pairs `[name, points]`: what each person said, the name first |
| `sections` | optional pairs `[title, points]` |
| `transcript_note`, `transcript` | where the transcript comes from; lines `[time, speaker, text]` |

Rules for the content:

- `due` only if a date or a time frame was said in the call. A date you suggest is written "Suggested: <date>". Never an invented deadline presented as agreed.
- `analysis` only with things said in the call, each backed by a sentence someone actually said. An empty group is not printed.
- Transcript: one paragraph per turn, consecutive turns of the same person merged.
- A passage you cannot understand is written "(unclear)". Never fill gaps.
- What does not fit moves by itself to a "continued" page; the text never shrinks. Look at **every** PDF page before sharing: no cut text. If a "continued" page holds one or two items, shorten the texts in `data.json`.
- The client's logo: look in the client file, then on their website. Crop empty borders, or it comes out tiny. Not found: make the minutes without it and say so.
