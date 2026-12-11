# The minutes file

`scripts/minutes.py` turns one JSON file into three files with the same name: a PDF to work on, an `.doc.html` that Google Drive or Word open as an editable document, and Markdown.

```
python3 scripts/minutes.py data.json ~/MKDA/output/calls --lang en --brand "<brand>" --accent "<color_accent>" --second "<a second colour>"
```

Take `--brand` and `--accent` from `~/MKDA/profile.md`. The PDF needs Chrome or Chromium; without it, add `--no-pdf` and say so. Example data: [example.json](example.json).

| Key | What goes in it |
|---|---|
| `file` | `YYYY-MM-DD - <client> - <person>` |
| `title`, `title2` | the call in a few words, then who it was with |
| `subtitle` | one line of context |
| `parties` | `[user, other person]`: the first gets the accent colour, the second the other colour |
| `meta` | pairs `[label, value]`: date, time, length, who was there |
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
- Before sharing, look at the PDF pages: no near-empty pages, no cut text.
