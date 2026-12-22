# Reels and moving pieces

Videos are HTML pages rendered by [HyperFrames](https://github.com/heygen-com/hyperframes) (Apache-2.0). Animation uses GSAP, downloaded by `doctor.mjs --install` under its own licence.

`new.mjs reel` makes a 1080×1920 page, `new.mjs slide` a 1080×1350 one.

- Root: `data-composition-id`, `data-start="0"`, `data-duration` in seconds, `data-width`, `data-height`.
- One paused GSAP timeline in `window.__timelines["main"]`. Everything must be seekable: no timers, no random, no CSS animation, no requests to the network.
- Each sentence is an element with `data-line`. Screens and images that text must not touch get `data-block`.
- Wanted annotations get `data-over`.

## Rules

- A reel is 15 s, one idea per scene; up to 30 only when the user asks. 4-8 s for a moving slide or story.
- Frame 0 already shows the question or promise **and** the real thing. The question closes only at the end.
- A visual change every 1-3 s, with pauses to read.
- A sentence stays for 0.3 s a word, never under 1.5 s. 14 words at most. Once in, it keeps moving gently: nothing stands still for more than half a second, except the ending.
- Full frames: text and images fill at least two thirds of the usable height, apart from the instant text comes in. Minimal looks come from one big lead element, not from empty space.
- Nothing overlaps, transitions included: a scene comes in when the previous one has left.
- Reels and stories: text and important things between 168 and 1600 px from the top.
- The last second is still.
- At least 3 ways of moving and 4 framings, each pointing at something. Not the opening, main transition or close of the last three reels.
- Show the real thing (app, product, footage), not a metaphor of it.

## Direction first

In `research.md`: three ideas in a line each, the one chosen, the object that crosses the video, then the beats with second, framing, movement and **what on screen causes the next scene**.

## Footage

`node scripts/video.mjs format <video> --ratio 9:16 [--mute] [--from 3 --for 15]` crops and converts to H.264, 30 fps.
Sound effects, only in stories and only if the user wants them: a few, each caused by something on screen (a click on a tap, a swish on a passage, a pop on a number), different from the last job, from a library whose licence allows it.
Music: none is added. The user picks it, so the rights are theirs to check.

## If the tools are missing

Deliver the direction as a table (second, what is seen, sentence, movement, cause) so it can be edited in any app.
