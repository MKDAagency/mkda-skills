# Joining a Google Meet call and reading the captions

Claude never speaks and never hears the audio. It reads the captions Meet shows on the page.

## Joining

1. Open a new tab in the user's Chrome (Claude in Chrome) and go to the link.
2. In the waiting screen **turn off microphone and camera** and check the buttons now say "Turn on". Meet turns them back on after every reload: check again each time.
3. The user is usually already in the call with the same account:
   - never **"Switch here"**: it moves their call into this tab;
   - never **"Join here too"**: two devices with audio make feedback in the speakers;
   - choose **"Use companion mode"**: no speakers, no microphone, only screen and captions.
4. Never sign in with other credentials.
5. Turn on captions (button or the `c` key), in the language of the call.
6. Two people in the list means the user and Claude: the guest has not joined yet, empty captions are normal.
7. Meet's own note taking (for example "Take notes with Gemini") tells everyone in the call: suggest it, never turn it on yourself.
8. Never write in the Meet chat and never touch other controls.

## Collecting the captions

Run this in the page. It keeps every block (speaker, text, time) while Claude waits, and saves a copy every 5 seconds.

```js
window.__mk = { blocks: [], seen: new WeakMap() };
clearInterval(window.__mkT);
// Meet trims the start of long blocks: merge instead of overwriting
window.__mkMerge = (full, txt) => {
  if (!full) return txt;
  if (txt.startsWith(full.slice(0, 40)) || full.includes(txt))
    return txt.length >= full.length ? txt : full;
  for (let k = Math.min(full.length, txt.length); k > 15; k--) {
    if (full.endsWith(txt.slice(0, k))) return full + txt.slice(k);
  }
  const i = full.lastIndexOf(txt.slice(0, 30));
  if (i >= 0) return full.slice(0, i) + txt;
  return full + " … " + txt;
};
const grab = () => {
  // the label follows Meet's language: add yours if it is not here
  const reg = document.querySelector('[role="region"][aria-label="Captions"], [role="region"][aria-label="Sottotitoli"], [role="region"][aria-label="Subtítulos"], [role="region"][aria-label="Sous-titres"], [role="region"][aria-label="Untertitel"]');
  if (!reg) return;
  for (const el of reg.querySelectorAll(":scope > div")) {
    const spk = el.querySelector(".NWpY1d")?.innerText.trim() || el.children[0]?.innerText.trim();
    const txt = el.children[1]?.innerText.trim();
    if (!txt) continue;
    let b = __mk.seen.get(el);
    if (!b) {
      b = { spk, txt, ts: new Date().toLocaleTimeString("it-IT") };
      __mk.seen.set(el, b);
      __mk.blocks.push(b);
    } else if (b.txt !== txt) b.txt = __mkMerge(b.txt, txt);
  }
};
window.__mkT = setInterval(grab, 500);
// backup copy: survives a page reload
clearInterval(window.__mkS);
window.__mkS = setInterval(
  () => localStorage.setItem("mkda_call_<meet-code>", JSON.stringify(__mk.blocks)),
  5000,
);
```

Structure checked in December 2026: each block is a direct child of the captions region; child 0 is the name, child 1 the text. Right after installing, check that `__mk.blocks.length` grows when someone speaks. If it stays at 0 while the page shows captions, Meet changed its page: look at the children of the region and fix the selectors.

## Staying until the end

- Loop: wait about 60 seconds, read `__mk.blocks` and the number of people, save the new blocks to a transcript file in the working folder.
- **The call is over only when** the page says the call ended or you left; the other people left and only the user (or nobody) remains; the tab disappears; or the user says so. Silence and pauses are not the end. Never ask "is it over?".
- At the end: a last read, leave with the red button if still in, close the tab. If the tab is gone, open `https://meet.google.com/landing` (not the call link) and read `localStorage.getItem('mkda_call_<meet-code>')`.
- Tool output may be cut at about 1,000 characters: put the text in `window.__T` and read it in slices. First remove the duplicates Meet leaves while it corrects a sentence ("partial … partial, complete").
