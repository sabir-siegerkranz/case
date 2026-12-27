import sys, re, os, wave, subprocess, numpy as np, hashlib, json, tempfile, html
sys.path.insert(0,"/home/claude/scripts")
import stress_fix as S
from content import INTRO, STOPS
from multiprocessing import Pool
VOICE=sys.argv[1]; OUT=sys.argv[2]; RATE=sys.argv[3] if len(sys.argv)>3 else "103"
BREAK_MS=150; SENT_GAP=0.32; PARA_GAP=1.6; CMD_GAP=2.5   # CMD_GAP: after a request to the listener, time to look around
CMD=re.compile(r"(?i)\b(найдите|подойдите|пройдите|перейдите|зайдите|поднимите|посмотрите|смотрите|обратите|выделите)\b")
PITCH=os.environ.get("PITCH",{"elena":"85"}.get(VOICE,"100"))
os.makedirs(OUT,exist_ok=True); TMP=os.path.join(tempfile.gettempdir(),"rh"); os.makedirs(TMP,exist_ok=True)
def prep(t):
    t=S.annotate(t)
    t=S.pauses(t.replace("«","").replace("»",""))   # before acronyms are spelled out
    t=t.replace("ГДР","гэ дэ эр").replace("СС","эс эс")
    return t
def tts(args):
    idx,text=args
    p=os.path.join(TMP,f"{VOICE}_{idx}.wav")
    if os.path.exists(p): os.remove(p)
    ssml=[]
    if S.BRK in text:
        body=html.escape(text,quote=False).replace(S.BRK,f'<break time="{BREAK_MS}ms"/>')
        text=f'<?xml version="1.0"?><speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="ru">{body}</speak>'
        ssml=["-s"]
    subprocess.run(["RHVoice-test",*ssml,"-p",VOICE,"-r",RATE,"-t",PITCH,"-o",p],input=text.encode(),capture_output=True)
    if not os.path.exists(p): print("EMPTY:",text); return None
    with wave.open(p) as w: sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16)
    os.remove(p); return sr,x
def synth_item(i,text,pool):
    sents=[]; para_end=set()
    for line in text.split("\n"):
        for s in re.split(r"(?<=[.!?])\s+", line.strip()):
            if s.strip(): sents.append(prep(s.strip()))
        if sents: para_end.add(len(sents)-1)
    res=pool.map(tts,list(enumerate(sents)))
    assert all(res),"synthesis failed for a sentence"; sr=res[0][0]; chunks=[np.zeros(int(sr*0.5),dtype=np.int16)]  # lead-in: players swallow the start
    for k,(_,x) in enumerate(res):
        chunks.append(x); chunks.append(np.zeros(int(sr*max(PARA_GAP if k in para_end else SENT_GAP, CMD_GAP if CMD.search(sents[k].replace(S.A,"")) else 0)),dtype=np.int16))
    x=np.concatenate(chunks); wav=f"{OUT}/{i}.wav"
    with wave.open(wav,"wb") as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(x.tobytes())
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i",wav,"-af","loudnorm=I=-16:TP=-1.5:LRA=11","-ac","1","-ar","32000","-c:a","aac","-b:a","40k","-movflags","+faststart",f"{OUT}/{i}.m4a"],check=True)
    os.remove(wav); print(i,round(len(x)/sr),"s",flush=True)
if __name__=="__main__":
    items=[(INTRO["id"],INTRO["text"])]+[(c["id"],c["text"]) for st in STOPS for c in st["chapters"]]
    with Pool(4) as pool:
        for i,t in items: synth_item(i,t,pool)
