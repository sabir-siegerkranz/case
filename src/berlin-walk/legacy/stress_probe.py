import sys, re, subprocess, hashlib, os, json
from multiprocessing import Pool
sys.path.insert(0,"/home/claude/scripts")
from content import INTRO, STOPS
V="аеёиоуыэюя"
texts=[INTRO["text"]]+[c["text"] for s in STOPS for c in s["chapters"]]
words=set()
for t in texts:
    for w in re.findall(r"[А-Яа-яЁё]+",t):
        w=w.lower()
        if sum(ch in V for ch in w)>=2 and "ё" not in w: words.add(w)
words=sorted(words)
def synth(args):
    text,tag=args
    p=f"/home/claude/work/stress/{tag}_{os.getpid()}.wav"
    subprocess.run(["RHVoice-test","-p","anna","-o",p],input=text.encode(),capture_output=True)
    if not os.path.exists(p): return None
    h=hashlib.md5(open(p,"rb").read()).hexdigest(); os.remove(p); return h
def probe(w):
    plain=synth((w,"p"))
    pos=[i for i,ch in enumerate(w) if ch in V]
    res=[]
    for i in pos:
        v=w[:i+1]+"́"+w[i+1:]
        h=synth((v,"v"))
        if h is not None and h==plain:
            res.append(i); break
    return w,res
if __name__=="__main__":
    # determinism check
    print("deterministic:",synth(("посмотрите","a"))==synth(("посмотрите","b")))
    print(len(words),"words")
    with Pool(2) as p: out=p.map(probe,words,chunksize=8)
    json.dump({w:r for w,r in out},open("/home/claude/work/stress/default.json","w"),ensure_ascii=False)
    amb=[w for w,r in out if len(r)!=1]
    print("not uniquely determined:",len(amb),amb[:30])
