# Finds the silences of each clip: threshold = noise floor (10th percentile) + 8 dB, minimum 0.3 s.
# usage: python3 silence.py clip1.mp4 [clip2 ...]      python3 silence.py --selftest
import array, math, subprocess, sys

MIN, WIN, SR = 0.3, 0.05, 16000


def envelope(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True).stdout
    a = array.array("h", raw)
    n = int(SR * WIN)
    return [20 * math.log10(math.sqrt(sum(x * x for x in a[i:i + n]) / n) / 32768 + 1e-9) for i in range(0, len(a) - n, n)]


def silences(env):
    srt = sorted(env)
    floor = srt[len(env) // 10]
    thr = floor + 8
    segs, i = [], 0
    while i < len(env):
        if env[i] < thr:
            j = i
            while j < len(env) and env[j] < thr:
                j += 1
            if (j - i) * WIN >= MIN:
                segs.append((round(i * WIN, 2), round(j * WIN, 2)))
            i = j
        else:
            i += 1
    return floor, thr, segs


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        env = [-60.0] * 20 + [-20.0] * 40 + [-60.0] * 10 + [-20.0] * 30
        assert silences(env)[2] == [(0.0, 1.0), (3.0, 3.5)], silences(env)
        print("silence selftest ok")
        sys.exit(0)
    for p in sys.argv[1:]:
        e = envelope(p)
        floor, thr, segs = silences(e)
        print(f"{p.split('/')[-1]} duration={len(e) * WIN:.2f}s floor={floor:.1f}dB threshold={thr:.1f}dB silences={segs}")
