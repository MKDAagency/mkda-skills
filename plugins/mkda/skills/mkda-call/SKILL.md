---
name: mkda-call
description: Joins your Google Meet call, reads the captions, gives quiet tips and writes the minutes (next steps, analysis, transcript) as PDF and editable doc. Use for meetings and calls.
license: Apache-2.0
---

# mkda-call

Claude takes notes for you during a Google Meet call. It joins from your Chrome without microphone or speakers, reads the captions, and at the end writes the minutes: outcome, next steps, what went well, what each person said, the transcript. If you are on your phone, it works from Meet's own notes or from a voice message.

Work and reply in the user's language.

**Read first, every time:** [references/learning.md](references/learning.md) (the user's layer, which wins over everything here). The user's rules for this skill are in `~/MKDA/rules/call.md`. Before joining, read [references/meet.md](references/meet.md); before writing the minutes, [references/minutes.md](references/minutes.md).

Paths such as `scripts/minutes.py` are relative to this skill's folder; run them with that folder's absolute path.

## Progress

List the phases at the start (call, join, listen, minutes, follow-up). After each, one line with a bar: `▓▓▓░░ 3/5 · Call ended, now the minutes`.

## 1. Find the call

- A `meet.google.com/...` link from the user, otherwise the current or next event of today in their calendar, if a calendar tool is connected. Nothing found: ask for the link. Never guess.
- Keep any context the user gives (client, job ad, earlier messages): it goes into the minutes.
- If a CRM or notes tool is connected, read what it knows about this person and give the user **five lines** before the call: who they are, where things stand, open proposals, last contact. Nothing found: say so in one line.

## 2. Choose how to listen

Say in one line which way you take, and why.

1. **Claude in Chrome on the user's computer** (best): join in companion mode, read the captions live. Follow [references/meet.md](references/meet.md). This works even if the user talks from their phone, as long as the computer is on.
2. **The user is on the phone and no computer is available**: Claude cannot join. Ask the user to turn on Meet's own note taking if their account has it (it tells everyone in the call) and to write "done" at the end. Then find the notes in Google Drive (created today, title with the meeting name or "notes"), read them, and go to step 4. The transcript note says where the text comes from.
3. **Neither**: right after the call, the user sends a voice message or a few lines. Write the minutes from that, with the transcript note "No transcript: minutes from the user's account" and no sentence put in the other person's mouth.

If a way does not work for this user (no note taking in their account, for example), save it as a rule so you skip it next time.

## 3. During the call (way 1)

- Stay until the call is really over (see [references/meet.md](references/meet.md)). Never ask "is it over?".
- **Quiet tips**: every 2-3 minutes, only when useful, one line to the user: a question to ask, an objection to handle, a fact about the client. Never a summary of what they just heard. Nothing useful: no message.
- Never speak, never write in the Meet chat, never turn on recording or note taking by yourself.

## 4. Minutes

1. Fill a `data.json` as in [references/minutes.md](references/minutes.md), from the captions or the notes.
2. Run `scripts/minutes.py` with the brand, logo and colours from `~/MKDA/profile.md`, and the client's logo if there is one. The PDF has 16:9 pages to read on screen. Output in `~/MKDA/output/calls/`.
3. Look at every PDF page before showing them.
4. If Google Drive is connected and the user wants it there, upload the `.doc.html` as an editable Google Doc and the PDF as it is, in the folder the user chose the first time (save it as a rule). Transcripts are internal: never in a folder shared with the other person.

Never invent: deadlines only if said in the call, analysis only with sentences that were said, "(unclear)" where the captions are not.

## 5. After the call

- **Client file**: if the call is with a client, add the date, the outcome and the decisions to `~/MKDA/clients/<name>.md`, so the next job starts from there.
- **Tasks and records**: if a CRM or task tool is connected, show the user a short summary (the client, one task per step they own, the outcome, a status change if one makes sense) and write it **only after a yes**. Never create clients, proposals, contracts or payments from here.
- **No follow-up email on your own initiative**, not even as a draft. Write one only when asked, and never send it without a yes.
- Files meant for the other person carry no "v1" or "v2" in the name.
- Remind the user, once, that transcribing a call needs the consent of the people in it.

## Limits

- Without captions on, Claude hears nothing.
- Meet changes its page from time to time: if the captions stop arriving, the selectors in [references/meet.md](references/meet.md) need a fix.
