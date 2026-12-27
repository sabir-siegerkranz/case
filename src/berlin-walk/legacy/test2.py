import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox","--autoplay-policy=no-user-gesture-required"])
        ctx=await b.new_context(viewport={"width":390,"height":844},device_scale_factor=2,is_mobile=True,has_touch=True,
            geolocation={"latitude":52.5160,"longitude":13.3990,"accuracy":25},permissions=["geolocation"])
        pg=await ctx.new_page(); errs=[]
        pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.goto("file:///home/claude/work/out/berlin-walk.html"); await pg.wait_for_timeout(1500)
        await pg.screenshot(path="/home/claude/work/t1.png")
        # locate + heading
        await pg.click("#bLoc"); await pg.wait_for_timeout(1500)
        await pg.evaluate("window.dispatchEvent(new DeviceOrientationEvent('deviceorientationabsolute',{alpha:300,absolute:true}))")
        await pg.wait_for_timeout(300)
        await pg.evaluate("for(let i=0;i<12;i++) window.dispatchEvent(new DeviceOrientationEvent('deviceorientationabsolute',{alpha:300,absolute:true}))")
        await pg.wait_for_timeout(800)
        await pg.screenshot(path="/home/claude/work/t2.png")
        print("cone:",await pg.evaluate("(()=>{const c=document.querySelector('.cone');return c.style.display+' '+c.style.transform})()"))
        # open popup of stop 3 via chip, play chapter
        await pg.click(".chip:nth-child(4)"); await pg.wait_for_timeout(1500)
        await pg.click(".leaflet-popup .ch"); await pg.wait_for_timeout(1200)
        await pg.screenshot(path="/home/claude/work/t3.png")
        # expand sheet
        await pg.click("#grab"); await pg.wait_for_timeout(600)
        await pg.screenshot(path="/home/claude/work/t4.png")
        print("errors:",errs)
        await b.close()
asyncio.run(main())
