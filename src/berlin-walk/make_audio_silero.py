# -*- coding: utf-8 -*-
"""Silero synthesis (local, Russian). Usage: python make_audio_silero.py <model.pt> <outdir> [recording id ...]
Reads tours/$TOUR/text/ru.json (TOUR defaults to classic-ru). Text changes below are for TTS only; the tour text stays as is."""
import sys, re, os, wave, html, json, subprocess, numpy as np, torch
import stress_fix as S
HERE = os.path.dirname(os.path.abspath(__file__))
REC = json.load(open(os.path.join(HERE, "tours", os.environ.get("TOUR", "classic-ru"), "text", "ru.json"), encoding="utf-8"))["rec"]

VOICE = os.environ.get("VOICE", "aidar"); SR = 48000
LEAD = 0.5; SENT_GAP = 0.32; PARA_GAP = 1.6; CMD_GAP = 2.5
VOWEL_BREAK_MS = int(os.environ.get("VOWEL_BREAK_MS", "0"))   # 0 = off (the rule was made for RHVoice)
CMD = re.compile(r"(?i)\b(найдите|подойдите|пройдите|перейдите|зайдите|поднимите|посмотрите|смотрите|обратите|выделите)\b")
# German compounds: two words with two stresses (approved by ear: "хаус", "плац")
GERMAN = {"Александерхаус": "Алекс+андер х+аус", "Беролинахаус": "Берол+ина х+аус",
          "Александерплац": "Алекс+андер пл+ац", "Бебельплац": "Б+ебель пл+ац",
          "Беренштрассе": "Б+ерен штр+ассе", "Францёзише штрассе": "Франц+ёзише штр+ассе", "Дрезднер-банка": "Др+езднер б+анка",
          "Маркграфенштрассе": "Маркгр+афен штр+ассе", "Антон-Вильгельм-Амо-штрассе": "Антон Вильгельм Амо штр+ассе",
          "Моренштрассе": "М+орен штр+ассе", "Фридрихштрассе": "Фридрих штр+ассе", "Циммерштрассе": "Циммер штр+ассе",
          "Вильгельмштрассе": "Вильгельм штр+ассе", "Нидеркирхнерштрассе": "Нид+еркирхнер штр+ассе",
          "Штреземанштрассе": "Штр+еземан штр+ассе", "Лейпцигер штрассе": "Л+ейпцигер штр+ассе", "Гропиус-бау": "Гр+опиус б+ау",
          "Бернауэр штрассе": "Б+ернауэр штр+ассе", "Тойфельсберг": "Т+ойфельсберг"}

def plus(t):
    """our stress mark (U+0301 after the vowel) -> Silero '+' before the vowel"""
    return re.sub(f"([аеёиоуыэюяАЕЁИОУЫЭЮЯ]){S.A}", r"+\1", t)

def prep(t):
    for k, v in GERMAN.items():
        t = re.sub(rf"\b{k}", v, t)
    t = S.annotate(t).replace("«", "").replace("»", "")
    if VOWEL_BREAK_MS:
        t = S.pauses(t)
    t = t.replace("ГДР", "гэ дэ эр").replace("СС", "эс эс")
    return plus(t)

def say(model, text):
    if S.BRK in text:
        body = html.escape(text, quote=False).replace(S.BRK, f'<break time="{VOWEL_BREAK_MS}ms"/>')
        return model.apply_tts(ssml_text=f"<speak>{body}</speak>", speaker=VOICE, sample_rate=SR).numpy()
    return model.apply_tts(text=text, speaker=VOICE, sample_rate=SR).numpy()

def synth(model, cid, text, out):
    sil = lambda s: np.zeros(int(SR * s), np.float32)
    chunks = [sil(LEAD)]
    for line in filter(str.strip, text.split("\n")):
        sents = [s for s in re.split(r"(?<=[.!?])\s+", line.strip()) if s]
        for k, s in enumerate(sents):
            gap = PARA_GAP if k == len(sents) - 1 else SENT_GAP
            if CMD.search(s):
                gap = max(gap, CMD_GAP)
            chunks += [say(model, prep(s)), sil(gap)]
    x = (np.clip(np.concatenate(chunks), -1, 1) * 32767).astype(np.int16)
    wav = f"{out}/{cid}.wav"
    with wave.open(wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x.tobytes())
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                    "-ac", "1", "-ar", "32000", "-c:a", "aac", "-b:a", "32k" if cid.startswith("s_") else "40k", "-movflags", "+faststart",
                    f"{out}/{cid}.m4a"], check=True)
    os.remove(wav)
    print(cid, round(len(x) / SR), "s", flush=True)

if __name__ == "__main__":
    model = torch.package.PackageImporter(sys.argv[1]).load_pickle("tts_models", "model")
    out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    items = [(i, r["text"]) for i, r in REC.items()]
    for cid, text in items:
        if not sys.argv[3:] or cid in sys.argv[3:]:
            synth(model, cid, text, out)
