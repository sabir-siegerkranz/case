import sys
voice,out,cid=sys.argv[1],sys.argv[2],sys.argv[3]
sys.argv=["x",voice,out,sys.argv[4] if len(sys.argv)>4 else "103"]
import make_audio_rh as M
from content import STOPS
from multiprocessing import Pool
if __name__=="__main__":
    t=[c["text"] for s in STOPS for c in s["chapters"] if c["id"]==cid][0]
    with Pool(2) as p: M.synth_item(f"{cid}_{voice}",t,p)
