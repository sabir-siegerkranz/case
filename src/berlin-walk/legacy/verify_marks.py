import re,sys,subprocess,hashlib,os
sys.path.insert(0,"/home/claude/scripts")
import stress_fix as S
from content import INTRO, STOPS
from multiprocessing import Pool
S.FIX.clear(); S.CTX.clear()
texts=[INTRO["text"]]+[c["text"] for s in STOPS for c in s["chapters"]]
sents=[]
for t in texts:
    for line in t.split("\n"):
        for s in re.split(r"(?<=[.!?])\s+",line.strip()):
            if s.strip(): sents.append(s.strip().replace("ГДР","гэ дэ эр").replace("СС","эс эс").replace("«","").replace("»","").replace("НАТО","нато").replace("ЮНЕСКО","юнеско"))
def h(text):
    p=f"/tmp/v_{os.getpid()}.wav"
    if os.path.exists(p): os.remove(p)
    subprocess.run(["RHVoice-test","-p","anna","-o",p],input=text.encode(),capture_output=True)
    r=hashlib.md5(open(p,"rb").read()).hexdigest() if os.path.exists(p) else None
    return r
def chk(s):
    return s, h(s)==h(S.annotate(s)), S.annotate(s)
if __name__=="__main__":
    with Pool(4) as p: res=p.map(chk,sents,chunksize=4)
    bad=[r for r in res if not r[1]]
    print(len(sents),"sentences, mismatched:",len(bad))
    for s,_,a in bad[:12]: print(a[:200])
