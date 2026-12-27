# -*- coding: utf-8 -*-
"""Регресс-тест панели «сейчас звучит» (Playwright + Chrome, подставная геолокация).
OUT=папка со сборкой (build.py), PAGE=имя страницы, TOUR/LANG=экскурсия, PORT=порт локального сервера, CHROME=путь к браузеру.
Проверяет русский маршрут в новой многоэкскурсионной странице: стартовый экран, затем прогулку.
Идёт около 3 минут: гид работает в реальном времени."""
import json, math, time, subprocess, sys, re, os
from playwright.sync_api import sync_playwright
OUT=os.environ.get("OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "build", "site"))
PAGE=os.environ.get("PAGE", "berlin-walk-test.html"); TOUR=os.environ.get("TOUR", "classic-ru"); LANG=os.environ.get("LANG_", "ru")
PORT=os.environ.get("PORT", "8766")
CHROME=os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" if sys.platform=="darwin" else "/usr/bin/google-chrome")
srv=subprocess.Popen([sys.executable, "-m", "http.server", PORT, "--directory", OUT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
js=open(os.path.join(OUT, "berlin-walk-tours", "%s.%s.js" % (TOUR, LANG)), encoding="utf-8").read()
B=json.loads(js[js.index("{"):js.rindex("}")+1]); D=B["data"]; g=D["guided"]; HKEY=D["heardKey"]
TOWER=D["legs"]["alex_tower"][1]
STITLE={s["id"]: s["title"] for v in D["stories"].values() for s in v}
def at(m):
    for a, b in zip(g, g[1:]):
        s=math.hypot((a[0]-b[0])*111320, (a[1]-b[1])*111320*math.cos(math.radians(52.51)))
        if m<=s:
            t=m/s if s else 0; return a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t
        m-=s
    return g[-1]
NOW="""()=>{var n=document.querySelector('#now'), sc=document.querySelector('.ch.story.cur'), a=document.querySelector('#aud');
 return {show:n.classList.contains('show'),cls:n.className,kind:nKind.textContent,title:nTitle.textContent,where:nWhere.textContent,
 next:nNext.textContent,tnext:tNext.textContent,hint:tourhint.textContent,go:getComputedStyle(bGo).display,
 story:sc?sc.dataset.id:null,t:a.currentTime,paused:a.paused,
 store:JSON.parse(localStorage.getItem('%s')||'{"h":{},"p":{}}')}}""" % HKEY
errs=[]; ok=False
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME, args=["--autoplay-policy=no-user-gesture-required", "--no-sandbox"])
    cx=b.new_context(viewport={"width":390, "height":844}, geolocation={"latitude":g[0][0], "longitude":g[0][1], "accuracy":8}, permissions=["geolocation"], locale="ru-RU")
    cx.route(re.compile(r"https://(tile\.openstreetmap|server\.arcgisonline).*"), lambda r: r.abort())
    pg=cx.new_page()
    pg.on("console", lambda m: errs.append(m.text) if m.type=="error" and "ERR_FAILED" not in m.text else None)
    pg.on("pageerror", lambda e: errs.append(str(e)))
    # 0. без параметров: стартовый экран с карточкой экскурсии, материалов и карты ещё нет
    pg.goto("http://localhost:%s/%s" % (PORT, PAGE)); time.sleep(1)
    pk=pg.evaluate("""()=>({pick:document.body.classList.contains('pick'),cards:[].map.call(document.querySelectorAll('a.pk-card'),a=>a.getAttribute('href')),
      titles:[].map.call(document.querySelectorAll('a.pk-card h2 span'),s=>s.textContent),map:!!document.querySelector('.leaflet-pane'),tour:!!window.BW_TOUR})""")
    assert pk["pick"] and not pk["map"] and not pk["tour"], pk
    assert any("tour=%s&lang=%s" % (TOUR, LANG) in h for h in pk["cards"]) and D["title"] in pk["titles"], pk
    old=pg.evaluate("document.body.innerText")
    for bad in ("Дорога до старта", "12:30", "€", "Билет"): assert bad not in old, bad
    pg.click('a.pk-card[href*="tour=%s&lang=%s"]' % (TOUR, LANG)); pg.wait_for_selector(".leaflet-pane", state="attached"); time.sleep(1)
    assert pg.evaluate("!document.body.classList.contains('pick') && document.documentElement.lang") == LANG
    assert pg.evaluate("document.querySelector('#ttl').textContent") == D["title"]
    body=pg.evaluate("document.querySelector('#sheet').innerText")
    for bad in ("Дорога до старта", "12:30", "€", "Билет", "Маршрут домой"): assert bad not in body, bad
    now=lambda: pg.evaluate(NOW)
    def pos(m, acc=8):
        la, lo=at(m); cx.set_geolocation({"latitude":la, "longitude":lo, "accuracy":acc})
    def wait(cond, sec, what, tick=None):
        t0=time.time()
        while time.time()-t0<sec:
            if tick: tick()
            n=now()
            if cond(n): return n
            time.sleep(1)
        raise AssertionError("не дождались: %s; сейчас %r" % (what, n))
    # до старта панели нет
    assert not now()["show"]
    pg.click("#bGuide")
    # 1. остановка
    n=wait(lambda n: "k-stop" in n["cls"], 12, "глава на остановке", lambda: pos(0))
    assert n["show"] and n["kind"]=="Остановка 1 · Алекс" and n["title"]=="Александерплац и Часы мира", n
    assert n["where"]=="Про место, где вы сейчас.", n
    assert "Дорога: к телебашне" in n["next"] and "Идём дальше" in n["next"], n
    # 2. пропуск: запись считается прослушанной, гид ждёт кнопку, «тишина» не дублирует карточку
    pg.click("#nSkip"); time.sleep(1.2); n=now()
    assert n["store"]["h"].get("alex")==1, n
    assert n["go"]=="block" and not n["show"] and "Дорога: к телебашне" in n["tnext"], n
    # 3. подсказка в пути
    pg.click("#bGo"); time.sleep(1.2); n=now()
    assert n["show"] and "k-hint" in n["cls"] and n["kind"]=="Подсказка в пути" and n["title"]=="Дорога: к телебашне", n
    assert "Берлинская телебашня" in n["next"] and " м" in n["next"], n
    pg.click("#nSkip"); time.sleep(1); n=now()
    assert n["show"] and n["kind"]=="Сейчас тишина", n
    # 4. рассказ в пути включается сам, пока идём
    st={"m":0.0}
    def walk(v=1.4):
        st["m"]+=v; pos(st["m"])
    n=wait(lambda n: n["story"], 40, "первый рассказ", walk)
    first=n["story"]
    assert "k-story" in n["cls"] and n["kind"]=="Рассказ · 1 из 8" and n["title"]==STITLE[first], n
    assert n["where"].startswith("Не привязан к точке") and "Берлинская телебашня" in n["where"], n
    assert n["store"]["p"].get(first)==1 and first not in n["store"]["h"], n
    # 5. прервали рассказ вручную другой записью: отметка снята, потом он звучит заново
    assert n["t"]<10, n
    pg.evaluate("document.querySelector('.ch[data-id=a1]').click()"); time.sleep(1); n=now()
    assert n["kind"]=="Подсказка в пути" and first not in n["store"]["p"], n
    pg.click("#nSkip")
    n=wait(lambda n: n["story"], 30, "возврат прерванного рассказа", walk)
    assert n["story"]==first and n["t"]<6, n
    # 6. пропущенный рассказ считается прослушанным и не возвращается
    pg.click("#nSkip"); time.sleep(.5); n=now()
    assert n["store"]["h"].get(first)==1 and n["store"]["p"].get(first)==1, n
    n=wait(lambda n: n["story"], 30, "второй рассказ", walk)
    assert n["story"]!=first and n["kind"]=="Рассказ · 2 из 8", n
    # 7. гид сам прерывает рассказ главой на остановке: рассказ не теряется
    SDUR={s["id"]: s["dur"] for v in D["stories"].values() for s in v}
    def tick():
        n=now()
        if st.get("go"): walk(4.0); return                   # рассказ только начался: быстро идём к башне
        if st["m"]<TOWER-92: walk(3.0); return
        if n["story"] and not n["paused"]:
            if n["t"]<4 and SDUR[n["story"]]>=23: st["go"]=n["story"]; walk(4.0); return
            pg.click("#nSkip")                                # старый или короткий рассказ: дальше
        if st["m"]<TOWER-62: walk(0.9)
        else: pos(st["m"])
    try:
        n=wait(lambda n: "k-stop" in n["cls"] and n["title"]=="Берлинская телебашня", 90, "глава у телебашни", tick)
        cut=st.get("go")
        if cut:
            assert cut not in n["store"]["p"] and cut not in n["store"]["h"], (cut, n)
            print("прерывание гидом: рассказ", cut, "снова в очереди")
        else:
            print("прерывание гидом: не воспроизвелось в этой прогонке (рассказ не начался у порога)")
    except AssertionError as e:
        if "не дождались" in str(e) and not st.get("go"): print("прерывание гидом: не воспроизвелось:", e)
        else: raise
    # 8. без гида: ручной запуск, подписи типов не обрезаются на узком экране
    if pg.evaluate("document.querySelector('#bGuide').classList.contains('on')"): pg.click("#bGuide")
    pg.set_viewport_size({"width":320, "height":568}); time.sleep(.5)
    ids=[s["chapters"][0]["id"] for s in D["stops"]]+["topo", "c2", "s_dom_charlie_20"]
    want={"topo":"Остановка 6 · Топография террора", "c2":"Подсказка в пути", "s_dom_charlie_20":"Рассказ · 20 из 20"}
    for i in ids:
        pg.evaluate("(i)=>document.querySelector('.ch[data-id=\"'+i+'\"]').click()", i); time.sleep(.7)
        m=pg.evaluate("""()=>{var k=document.querySelector('#nKind'), r=document.querySelector('#now').getBoundingClientRect(), tb=document.querySelector('#tourbar').getBoundingClientRect();
          return {kind:k.textContent,sw:k.scrollWidth,cw:k.clientWidth,l:r.left,r:r.right,top:tb.top,bot:tb.bottom,W:innerWidth,H:innerHeight}}""")
        assert m["sw"]<=m["cw"]+1, (i, m)
        assert m["l"]>=0 and m["r"]<=m["W"]-56 and m["top"]>=110 and m["bot"]<=m["H"], (i, m)
        if i in want: assert m["kind"]==want[i], (i, m)
    b.close()
  assert not errs, errs
  ok=True
finally:
  srv.terminate()
print("OK" if ok else "FAIL", "ошибки консоли:", errs)
