# Checks a finished export without touching it: size, frame rate, length, loudness, clipping.
# usage: python3 check_export.py <export.mp4> [--source original_clip] [--length 30-60]      --selftest
# Exit code 1 if something is wrong. LOOK means: judge it yourself. Needs ffmpeg and ffprobe.
import argparse, json, re, subprocess, sys

LUFS, TOLERANCE, PEAK = -14.0, 1.0, -1.0


def run(*cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    except FileNotFoundError:
        sys.exit(f"{cmd[0]} not found: install ffmpeg")


def probe(path):
    r = run("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path)
    if r.returncode:
        sys.exit(f"cannot read {path}: {r.stderr.strip()}")
    return json.loads(r.stdout)


def stream(info, kind):
    return next((s for s in info["streams"] if s["codec_type"] == kind), None)


def fps(s):
    n, d = (s.get("avg_frame_rate") or "0/1").split("/")
    return round(int(n) / int(d), 3) if int(d) else 0.0


def judge(lufs, peak):
    """Loudness is a target, a peak at 0 or above is an error."""
    return [("Loudness", f"{lufs:.1f} LUFS (social target {LUFS:.0f})", True if abs(lufs - LUFS) <= TOLERANCE else None),
            ("True peak", f"{peak:.1f} dBTP (best under {PEAK:.0f})", False if peak >= 0 else True if peak <= PEAK else None)]


def check(a):
    info = probe(a.export)
    v, sound = stream(info, "video"), stream(info, "audio")
    if not v:
        sys.exit("no video track")
    rows = [("Size", f"{v['width']}x{v['height']}", None)]
    f, src = fps(v), stream(probe(a.source), "video") if a.source else None
    rows.append(("Frame rate", f"{f} fps" + (f" (footage {fps(src)})" if src else ""), abs(f - fps(src)) < 0.01 if src else None))
    sec = float(info["format"]["duration"])
    lo, hi = (float(x) for x in a.length.split("-")) if a.length else (0, 0)
    rows.append(("Length", f"{sec:.1f} s", lo <= sec <= hi if a.length else None))
    if not sound:
        return rows + [("Audio", "no audio track", None)]
    log = run("ffmpeg", "-hide_banner", "-nostats", "-i", a.export, "-af", "loudnorm=print_format=json", "-f", "null", "-").stderr
    m = re.search(r"\{[^{}]*\}\s*$", log[:log.rfind("}") + 1])
    if not m:
        return rows + [("Audio", "loudness not measured", False)]
    d = json.loads(m[0])
    return rows + judge(float(d["input_i"]), float(d["input_tp"]))


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        assert [r[2] for r in judge(-14.4, -1.5)] == [True, True]
        assert [r[2] for r in judge(-9.0, 0.2)] == [None, False]
        assert judge(float("-inf"), float("-inf"))[0][2] is None
        assert fps({"avg_frame_rate": "30000/1001"}) == 29.97 and fps({"avg_frame_rate": "0/0"}) == 0.0
        print("selftest ok")
        sys.exit()
    p = argparse.ArgumentParser()
    p.add_argument("export"); p.add_argument("--source"); p.add_argument("--length", help="seconds, for example 30-60")
    rows = check(p.parse_args())
    for name, value, ok in rows:
        print(f"{({True: 'OK', False: 'WRONG', None: 'LOOK'})[ok]:6} {name}: {value}")
    sys.exit(1 if any(ok is False for *_, ok in rows) else 0)
