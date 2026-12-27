# -*- coding: utf-8 -*-
"""English narration with Kokoro (local, free). Text in, .m4a out; recordings whose text and settings did not change are skipped.

  .venv-tts/bin/python make_audio_kokoro.py <tour> [recording id ...]

Reads tours/<tour>/text/en.json and tours/pron/en.json, writes audio/en/<tour>/<id>.m4a.
Env: VOICE (default af_heart), LANGCODE (a = American, b = British), SPEED (default 1.0), FORCE=1 to redo everything.
Run with the environment active: VIRTUAL_ENV=.venv-tts PATH=.venv-tts/bin:$PATH (Kokoro fetches a small dictionary on first use).
"""
import sys, os, re, json, hashlib, subprocess, tempfile
import numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE = os.environ.get("VOICE", "af_heart"); LANG = os.environ.get("LANGCODE", "a"); SPEED = float(os.environ.get("SPEED", "1.0"))
SR = 24000; LEAD = 0.4; SENT_GAP = 0.3; PARA_GAP = 0.85

PRON = {k: v for k, v in json.load(open(os.path.join(HERE, "tours", "pron", "en.json"), encoding="utf-8")).items() if not k.startswith("_")}
_keys = sorted(PRON, key=len, reverse=True)
_rx = re.compile(r"(?<![\w/\[])(" + "|".join(re.escape(k) for k in _keys) + r")(?![\w\]])")


def prep(text):
    """Marks each known name with its pronunciation: [Name](/phonemes/). Curly quotes confuse the phonemiser, so they go."""
    text = text.replace("“", "").replace("”", "").replace("’", "'")
    return _rx.sub(lambda m: "[%s](/%s/)" % (m.group(1), PRON[m.group(1)]), text)


def synth(pipe, text):
    chunks = [np.zeros(int(SR * LEAD), np.float32)]; marks = []
    for para in filter(str.strip, text.split("\n")):
        sents = [s for s in re.split(r"(?<=[.!?])\s+", para.strip()) if s]
        for k, s in enumerate(sents):
            marks.append([round(sum(len(c) for c in chunks) / SR, 2), s])
            for _, _, audio in pipe(prep(s), voice=VOICE, speed=SPEED, split_pattern=None):
                chunks.append(np.asarray(audio, dtype=np.float32))
            chunks.append(np.zeros(int(SR * (PARA_GAP if k == len(sents) - 1 else SENT_GAP)), np.float32))
    return np.concatenate(chunks), marks


def main():
    tour = sys.argv[1]; only = set(sys.argv[2:])
    rec = json.load(open(os.path.join(HERE, "tours", tour, "text", "en.json"), encoding="utf-8"))["rec"]
    out = os.path.join(HERE, "audio", "en", tour); os.makedirs(out, exist_ok=True)
    state_path = os.path.join(out, ".done.json")
    state = json.load(open(state_path)) if os.path.exists(state_path) else {}
    todo = []
    for rid, r in rec.items():
        if only and rid not in only: continue
        key = hashlib.sha1(json.dumps([r["text"], VOICE, LANG, SPEED, PRON], ensure_ascii=False, sort_keys=True).encode()).hexdigest()
        if not os.environ.get("FORCE") and state.get(rid) == key and os.path.exists(os.path.join(out, rid + ".m4a")): continue
        todo.append((rid, r["text"], key))
    print("to do: %d of %d" % (len(todo), len(rec)), flush=True)
    if not todo: return
    from kokoro import KPipeline
    pipe = KPipeline(lang_code=LANG, repo_id="hexgrad/Kokoro-82M")
    for rid, text, key in todo:
        x, marks = synth(pipe, text)
        json.dump(marks, open(os.path.join(out, rid + ".marks.json"), "w", encoding="utf-8"), ensure_ascii=False)
        wav = os.path.join(tempfile.gettempdir(), "kokoro_%s.wav" % rid); sf.write(wav, x, SR)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ac", "1", "-ar", "32000",
                        "-c:a", "aac", "-b:a", "40k", "-movflags", "+faststart", os.path.join(out, rid + ".m4a")], check=True)
        os.remove(wav); state[rid] = key; json.dump(state, open(state_path, "w"))
        print("%-12s %4.0f s" % (rid, len(x) / SR), flush=True)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--show":      # print the marked-up text of one tour, to check the dictionary
        for rid, r in json.load(open(os.path.join(HERE, "tours", sys.argv[2], "text", "en.json"), encoding="utf-8"))["rec"].items():
            m = re.findall(r"\[[^\]]+\]\(/[^/]+/\)", prep(r["text"]))
            if m: print(rid, sorted(set(m)))
    else:
        main()
