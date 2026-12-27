# -*- coding: utf-8 -*-
# Overrides: word(lowercase, no marks) -> index of stressed vowel char (0-based), applied after RHVoice default
import os, re, json, unicodedata
A="́"
V="аеёиоуыэюя"
def mk(w, n):  # n = 1-based vowel position -> returns marked word
    vs=[i for i,ch in enumerate(w) if ch in V]
    i=vs[n-1]; return w[:i+1]+A+w[i+1:]
# explicit marked forms (lowercase), '+' not used; mark U+0301 directly
OVR = """
го́рода века́ ве́ка стены́ страны́ войны́ по́лки полу́ ча́са ку́пола смотри́те посмотри́те

а́лекс алекса́ндерхаус бероли́нахаус андре́ас анте́нной атеисти́ческим бе́ренс бра́нденбург бра́нденбурга бундеста́га
ге́йне демонти́ровали жандарменма́ркт интерье́р ке́стнера ке́те конце́ртхаус кото́рое кото́рую кото́рые кото́рый
ку́нстхалле ле́о ли́нден ли́хтенберг миха ми́ха неоренесса́нса напро́тив пане́лей пантео́на пе́теру прое́кта прое́кту
ре́йнхольд сте́лла фе́хтеру фонети́ческом фре́йда хе́льмштедт шлю́тера шпре́е ю́лиуса юне́ско
году́ са́мом са́мой са́мому са́мого созда́л утра́ ве́чера ли́бкнехт ва́йнахтсцаубер
гонта́рда ра́шдорфа бе́гас ульма́н шинке́ль ве́земан ни́деркирхнер цо́гмайеру
""".split()
FIX={}
for m in OVR:
    base=m.replace(A,"")
    if base=="зпамыслу": continue
    FIX[base]=m
FIX.pop("миха",None); FIX["миха"]="ми́ха"
D=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"stress","default.json")))
def mark_default(w):
    v=D.get(w)
    if v: return w[:v[0]+1]+A+w[v[0]+1:]
    return w
# context overrides on raw text (before word marking): regex -> replacement (already marked)
CTX=[(r"(свободы\s)слова\b", r"\1сло́ва")]
# short pauses (TTS only) where the voice glues words together; BRK is turned into <break/> in make_audio_rh
BRK="|"
VV="аеёиоуыэюя"
def pauses(text):
    # vowel + vowel across a word boundary; no pause after the one-letter words а/и/о/у, they lean on the next word
    text=re.sub(rf"(?i)(?<=[{VV}{A}])(?<!\b[аиоу])[ \t]+(?=[{VV}])", f" {BRK} ", text)
    # phrases reported as garbled
    return re.sub(r" (?=до сих пор)", f" {BRK} ", text)
def annotate(text):
    # ё words and already-marked words skipped
    for pat,rep in CTX: text=re.sub(pat,rep,text)
    acr={"НАТО":"На́то","ЮНЕСКО":"Юне́ско"}
    for k,v in acr.items(): text=text.replace(k,v)
    def sub(m):
        w=m.group(0)
        if A in w: return w
        lw=w.lower()
        if sum(ch in V for ch in lw)<2 or "ё" in lw: return w
        if lw in FIX: new=FIX[lw]
        else: return w   # RHVoice dictionary already stresses these correctly; marking clitics would break them
        if new==lw: return w
        # preserve capitalization of first letter
        if w[0].isupper(): new=new[0].upper()+new[1:]
        return new
    return re.sub(r"[А-Яа-яЁё]+́?[А-Яа-яЁё]*",sub,text)
if __name__=="__main__":
    import sys
    sys.path.insert(0,".")
    from content import INTRO, STOPS
    t=STOPS[0]["chapters"][0]["text"]
    print(annotate(t)[:600])
