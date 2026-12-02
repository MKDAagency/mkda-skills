# Is the end of each sentence a question or a statement? Uses the melody of the voice.
# usage: python3 tone.py clip1.mp4 [clip2 ...]   (needs ffmpeg, numpy and mlx-whisper: macOS)
#        python3 tone.py --selftest
# It prints, per sentence, the pitch change at the end and a suggestion: "?" or no final punctuation.
import subprocess, sys

SR = 16000
IMPERATIVE = ("divide", "check", "come", "choose", "go", "change", "look", "try", "call", "find", "calculate",
              "dividi", "controlla", "vieni", "scegli", "vai", "cambia", "guarda", "prova", "chiama", "trova", "calcola")
QUESTION_WORDS = ("do you", "how", "why", "when", "where", "who", "what", "which", "are you", "can you",
                  "sai", "da quanti", "quanti", "quante", "quanto", "come", "perché", "perche", "quando", "dove", "chi", "cosa", "quale", "quali", "vuoi", "hai", "puoi")


def is_question(final_st, slope, lexical, whisper_q, imperative):
    """final_st: semitones of the last 0.4 s against the sentence median; slope: semitones per second."""
    if imperative:
        return False
    rising = final_st > 1.5 and slope > 3.0
    return rising or (lexical and final_st > -2.0) or (whisper_q and final_st > -2.0)


def f0_frames(x, np, hop=0.01, win=0.04, fmin=70, fmax=350):
    n, h = int(win * SR), int(hop * SR)
    thr = np.percentile(np.abs(x), 60) * 0.6 + 1e-6
    lo, hi = int(SR / fmax), int(SR / fmin)
    out = []
    for i in range(0, len(x) - n, h):
        f = x[i:i + n] - x[i:i + n].mean()
        if np.sqrt((f ** 2).mean()) < thr * 0.5:
            out.append(np.nan)
            continue
        ac = np.correlate(f, f, "full")[n - 1:]
        if ac[0] <= 0:
            out.append(np.nan)
            continue
        seg = (ac / ac[0])[lo:hi]
        k = seg.argmax()
        out.append(SR / (lo + k) if seg[k] > 0.35 else np.nan)
    return np.array(out), hop


def analyse(x, t0, t1, np):
    f, hop = f0_frames(x[int(t0 * SR):int(t1 * SR)], np)
    if np.count_nonzero(~np.isnan(f)) < 12:
        return None
    st = 12 * np.log2(f / np.nanmedian(f))
    dur = len(f) * hop
    fin = st[int(max(0, (dur - 0.45) / hop)):int(max(1, (dur - 0.05) / hop))]
    fin = fin[~np.isnan(fin)]
    if len(fin) < 5:
        return None
    return float(np.mean(fin)), float(np.polyfit(np.arange(len(fin)) * hop, fin, 1)[0])


def main(paths):
    import numpy as np, mlx_whisper
    for p in paths:
        raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
        x = np.frombuffer(raw, dtype=np.float32)
        r = mlx_whisper.transcribe(p, path_or_hf_repo="mlx-community/whisper-large-v3-turbo", word_timestamps=True)
        print("==", p.split("/")[-1])
        sentences = []
        for s in r["segments"]:
            cur = []
            for w in s.get("words", []):
                cur.append(w)
                if w["word"].strip()[-1:] in ".?!…":
                    sentences.append(cur)
                    cur = []
            if cur:
                sentences.append(cur)
        for sen in sentences:
            text = "".join(w["word"] for w in sen).strip()
            t0, t1 = sen[0]["start"], sen[-1]["end"]
            a = analyse(x, t0, t1, np)
            low = text.lower()
            if a is None:
                print(f"  [{t0:.2f}-{t1:.2f}] {text}   (too short to hear the tone)")
                continue
            q = is_question(a[0], a[1], low.startswith(QUESTION_WORDS), text.endswith("?"), low.startswith(IMPERATIVE))
            print(f"  [{t0:.2f}-{t1:.2f}] {text}   end={a[0]:+.1f}st slope={a[1]:+.1f}st/s -> {'QUESTION ?' if q else 'statement (no final punctuation)'}")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        assert is_question(2.7, 8.0, True, False, False)         # rising voice
        assert not is_question(-3.7, -31.0, True, True, False)    # looks like a question, falls like a statement
        assert not is_question(-0.9, -42.0, False, True, True)    # imperative
        assert is_question(-1.1, -38.0, False, True, False)       # rhetorical question
        print("tone selftest ok")
        sys.exit(0)
    main(sys.argv[1:])
