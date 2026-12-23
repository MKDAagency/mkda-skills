#!/usr/bin/env python3
"""Behind-the-scenes stories: look at the clips, cut them, make one 9:16 video.

  story.py look [file ...]                        list the clips and draw contact sheets (default: the clips folder)
  story.py speech talking|ugc|interview clip ...  ready cuts, silences removed
  story.py make plan.json                         edit, check, then file the used clips
  story.py --selftest
"""
import array, io, json, math, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path

HOME = Path(os.environ.get("MKDA_HOME", Path.home() / "MKDA"))
BASE = Path(os.environ.get("MKDA_STORIES", HOME / "stories"))
CLIPS, READY, USED = (BASE / n for n in ("1-clips", "2-ready", "3-used"))
VIDEO = {".mov", ".mp4", ".m4v"}
W, H, FPS, MAX = 1080, 1920, 30, 60  # an Instagram story lasts 60 s at most
# longest pause kept (s) and slow zoom from the first to the last frame
KINDS = {"talking": (0.3, (1.05, 1.15)), "ugc": (0.3, (1.05, 1.15)), "interview": (0.6, (1.05, 1.10)), "broll": (None, None)}
MAC = sys.platform == "darwin"
H264 = ["h264_videotoolbox", "-b:v", "14M"] if MAC else ["libx264", "-preset", "veryfast", "-crf", "18", "-maxrate", "16M", "-bufsize", "32M"]


def tool(*args):
    try:
        return subprocess.run([str(a) for a in args], capture_output=True)
    except FileNotFoundError:
        sys.exit(f"{args[0]} is not installed: ffmpeg (with ffprobe) is needed")


def ff(*args):
    r = tool("ffmpeg", "-hide_banner", "-nostdin", "-y", *args)
    if r.returncode:
        sys.exit("ffmpeg: " + r.stderr.decode(errors="replace")[-1500:])
    return r


@lru_cache(None)
def to_sdr():
    """Phone HDR to Rec.709, otherwise colours look washed out once posted."""
    if b" zscale " in tool("ffmpeg", "-hide_banner", "-filters").stdout:
        return "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,"
    return "scale=out_color_matrix=bt709:out_primaries=bt709:out_transfer=bt709:out_range=tv:intent=perceptual,format=yuv420p,"


def info(p):
    r = tool("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", p)
    if r.returncode:
        sys.exit(f"Cannot read {p.name}: is the upload finished?\n{r.stderr.decode(errors='replace')}")
    d = json.loads(r.stdout)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    if not v:
        sys.exit(f"No video in {p.name}")
    rot = next((abs(int(s["rotation"])) for s in v.get("side_data_list", []) if "rotation" in s), 0)
    w, h = (v["height"], v["width"]) if rot % 180 else (v["width"], v["height"])
    return {"w": w, "h": h, "len": float(v.get("duration") or d["format"]["duration"]),
            "hdr": v.get("color_transfer") in ("arib-std-b67", "smpte2084"),
            "audio": any(s["codec_type"] == "audio" for s in d["streams"]),
            "time": d["format"].get("tags", {}).get("creation_time", "")}


def sheet(p, out):
    """Twelve frames with their second written on top."""
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        sys.exit("Pillow is not installed: python3 -m pip install pillow")
    i = info(p)
    step = i["len"] / 12
    raw = ff("-i", p, "-an", "-vf", f"fps=1/{step}:start_time=0:round=near,scale=-2:420", "-frames:v", 12,
             "-f", "image2pipe", "-c:v", "png", "-").stdout
    frames = [Image.open(io.BytesIO(b"\x89PNG" + x)) for x in raw.split(b"\x89PNG")[1:]]
    w, h = frames[0].size
    page = Image.new("RGB", (w * 6, h * ((len(frames) + 5) // 6)))
    font = ImageFont.load_default(30)
    for n, f in enumerate(frames):
        x, y = n % 6 * w, n // 6 * h
        page.paste(f, (x, y))
        ImageDraw.Draw(page).text((x + 8, y + 6), f"{(n + .5) * step:.1f}", font=font, fill="yellow", stroke_width=3, stroke_fill="black")
    page.save(out, quality=85)
    return i


def look(names):
    clips = [Path(n) for n in names] or [p for p in CLIPS.iterdir() if p.suffix.lower() in VIDEO]
    if not clips:
        sys.exit(f"No clips in {CLIPS}")
    out = Path(tempfile.mkdtemp(prefix="mkda-stories-"))
    jobs = [(p, out / f"{n:02d}-{p.stem}.jpg") for n, p in enumerate(clips)]
    with ThreadPoolExecutor(3) as ex:
        data = list(ex.map(lambda j: (*j, sheet(*j)), jobs))
    for p, page, i in sorted(data, key=lambda d: (d[2]["time"], d[0].name)):
        print(f"{p.name} | {i['len']:.1f}s | {i['w']}x{i['h']}{' HDR' if i['hdr'] else ''}{'' if i['audio'] else ' | no audio'} | {i['time']} | {page}")
    if not names:
        other = [p.name for p in CLIPS.iterdir() if p.suffix.lower() not in VIDEO and not p.name.startswith(".")]
        if other:
            print("Not videos, ignored:", ", ".join(other))


def spoken(db, step, pause, end):
    """Parts with a voice: from 0.08 s before the first sound to 0.2 s after the last."""
    if not db:
        return []
    floor = sorted(db)[len(db) // 10] + 8  # background noise + 8 dB
    parts = []
    for k, x in enumerate(db):
        if x < floor:
            continue
        if parts and k * step - parts[-1][1] < pause:
            parts[-1][1] = (k + 1) * step
        else:
            parts.append([k * step, (k + 1) * step])
    return [(round(max(a - .08, 0), 2), round(min(b + .2, end), 2)) for a, b in parts if b - a >= .15]  # no isolated clicks


def speech(p, pause):
    i = info(p)
    if not i["audio"]:
        return []
    a = array.array("h", ff("-i", p, "-vn", "-ac", 1, "-ar", 16000, "-f", "s16le", "-").stdout)
    return spoken([10 * math.log10(sum(x * x for x in a[k:k + 320]) / 320 + 1) for k in range(0, len(a) - 320, 320)], .02, pause, i["len"])


def prepare(plan):
    """Give every cut its zoom: by kind, one clip yes and one no, unless the plan says otherwise."""
    if not re.fullmatch(r"[\w-]+", plan["name"]):
        sys.exit("name: letters, numbers and hyphens only")
    cuts, moving = [dict(c) for c in plan["cuts"]], 0
    for c in cuts:
        kind = c.get("kind", plan.get("kind", "broll"))
        if kind not in KINDS:
            sys.exit(f"Unknown kind: {kind} ({', '.join(KINDS)})")
        zoom = KINDS[kind][1]
        if zoom:
            moving += 1
            zoom = zoom if moving % 2 else None
        c["zoom"] = c.get("zoom", zoom)
        if c["zoom"] and not all(1 <= z <= 1.5 for z in c["zoom"]):
            sys.exit(f"Zoom between 1 and 1.5: {c['zoom']}")
        if not 0 <= c["from"] < c["to"]:
            sys.exit(f"Wrong cut: {c}")
    total = sum(c["to"] - c["from"] for c in cuts)
    if not 0 < total <= MAX:
        sys.exit(f"Length {total:.1f}s: a story lasts up to {MAX}s")
    return cuts, total


def piece(c, src, i, out):
    n = round((c["to"] - c["from"]) * FPS)
    length = n / FPS
    v = to_sdr() if i["hdr"] else ""
    if c.get("fit", "fill") == "whole":
        v += (f"split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},gblur=40,eq=brightness=-0.12[s];"
              f"[b]scale={W}:{H}:force_original_aspect_ratio=decrease:force_divisible_by=2[d];[s][d]overlay=(W-w)/2:(H-h)/2,")
    else:
        v += f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}:(iw-ow)*{c.get('x', .5)}:(ih-oh)/2,"
    v += f"fps={FPS},tpad=stop_mode=clone:stop_duration=1,setsar=1"
    if c["zoom"]:
        z0, z1 = c["zoom"]
        m = f"(1-1/({z0}+{z1 - z0}*min(on/{max(n - 1, 1)}\\,1)))/2"
        x0, x1, y0, y1 = f"W*{m}", f"W*(1-{m})", f"H*{m}", f"H*(1-{m})"
        v += f",perspective=x0='{x0}':y0='{y0}':x1='{x1}':y1='{y0}':x2='{x0}':y2='{y1}':x3='{x1}':y3='{y1}':interpolation=cubic:eval=frame"
    v += ",format=yuv420p"
    sound = i["audio"] and not c.get("mute")
    inputs = ["-ss", c["from"], "-i", src] + ([] if sound else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"])
    a = (f"[{0 if sound else 1}:a:0]aresample=48000:async=1:first_pts=0,aformat=channel_layouts=stereo,volume={c.get('volume', 1)},"
         f"apad,atrim=0:{length},afade=t=in:d=0.04,afade=t=out:st={max(length - .04, 0)}:d=0.04[au]")
    ff(*inputs, "-filter_complex", f"[0:v:0]{v}[vi];{a}", "-map", "[vi]", "-map", "[au]", "-frames:v", n,
       "-c:v", *H264, "-profile:v", "high", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
       "-video_track_timescale", 30000, "-c:a", "pcm_s16le", "-map_metadata", -1, out)


def make(plan_file):
    text = Path(plan_file).read_text(encoding="utf-8")
    plan = json.loads(text)
    cuts, total = prepare(plan)
    name = plan["name"]
    used = USED / name
    files = {f: next((p for p in (CLIPS / f, used / f) if p.is_file()), None)
             for f in dict.fromkeys([c["file"] for c in cuts] + plan.get("left_out", []))}
    for f, p in files.items():
        if not p:
            sys.exit(f"Clip not found: {f}")
        if p.parent == CLIPS and (used / f).exists():
            sys.exit(f"{f} is already in {used}: choose another name for the story")
    data = {f: info(p) for f, p in files.items()}
    for c in cuts:
        if c["to"] > data[c["file"]]["len"] + .05:
            sys.exit(f"Cut outside the clip ({data[c['file']]['len']:.1f}s): {c}")
    READY.mkdir(parents=True, exist_ok=True)
    out, n = READY / f"{name}.mp4", 2
    while out.exists():
        out, n = READY / f"{name}-v{n}.mp4", n + 1
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        with ThreadPoolExecutor(3) as ex:
            list(ex.map(lambda x: piece(x[1], files[x[1]["file"]], data[x[1]["file"]], d / f"{x[0]}.mov"), enumerate(cuts)))
        (d / "l.txt").write_text("".join(f"file '{k}.mov'\n" for k in range(len(cuts))))
        joined = ["-f", "concat", "-i", d / "l.txt"]
        log = ff(*joined, "-map", "0:a", "-af", "ebur128", "-f", "null", "-").stderr.decode(errors="replace")
        lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1])
        # towards -14 LUFS, +12 dB at most so a quiet room does not become hiss
        gain = 0 if lufs <= -69 else min(-14 - lufs, 12)
        ff(*joined, "-c:v", "copy", "-af", f"volume={gain:.1f}dB,alimiter=limit=0.84:level=disabled,aresample=48000",
           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", d / "f.mp4")
        i = info(d / "f.mp4")
        if (i["w"], i["h"]) != (W, H) or abs(i["len"] - total) > .2:
            sys.exit(f"Check failed: {i}, expected {total:.1f}s")
        shutil.move(d / "f.mp4", out)
    used.mkdir(parents=True, exist_ok=True)
    for f, p in files.items():
        if p.parent == CLIPS:
            shutil.move(p, used / f)
    (used / "plan.json").write_text(text, encoding="utf-8")
    print(f"{out}\n{i['len']:.1f}s | {len(cuts)} cuts | audio {lufs:.1f} LUFS {gain:+.1f} dB | {out.stat().st_size / 1e6:.0f} MB")


def selftest():
    db = [10] * 25 + [60] * 50 + [10] * 25 + [60] * 50 + [10] * 40 + [60] * 2 + [10] * 8  # two sentences, 0.5 s pause, a click
    assert spoken(db, .02, .3, 4) == [(.42, 1.7), (1.92, 3.2)]
    assert spoken(db, .02, .6, 4) == [(.42, 3.2)]
    assert spoken([], .02, .3, 1) == []
    cut = lambda **k: {"file": "a.mov", "from": 0, "to": 2, **k}
    zooms = lambda *c, **k: [x["zoom"] for x in prepare({"name": "a", "cuts": list(c), **k})[0]]
    assert zooms(cut(), cut(kind="talking"), cut(), cut(kind="talking"), cut(kind="interview")) == [None, (1.05, 1.15), None, None, (1.05, 1.10)]
    assert zooms(cut(zoom=None), cut(zoom=[1, 1.2]), kind="ugc") == [None, [1, 1.2]]
    for wrong in ({"name": "../a", "cuts": [cut()]}, {"name": "a", "cuts": [cut(to=61)]}, {"name": "a", "cuts": []},
                  {"name": "a", "cuts": [cut(kind="x")]}, {"name": "a", "cuts": [cut(zoom=[1, 3])]}, {"name": "a", "cuts": [cut(to=0)]}):
        try:
            prepare(wrong)
        except SystemExit:
            continue
        raise AssertionError(wrong)
    print("selftest ok")


if __name__ == "__main__":
    cmd, rest = sys.argv[1:2], sys.argv[2:]
    if cmd == ["--selftest"]:
        selftest()
    elif cmd == ["look"]:
        CLIPS.mkdir(parents=True, exist_ok=True)
        look(rest)
    elif cmd == ["speech"] and len(rest) > 1 and KINDS.get(rest[0], (None,))[0]:
        for p in map(Path, rest[1:]):
            print(f"{p.name}:", ", ".join(f"{a}-{b}" for a, b in speech(p, KINDS[rest[0]][0])) or "no voice")
    elif cmd == ["make"] and len(rest) == 1:
        make(rest[0])
    else:
        sys.exit(__doc__)
