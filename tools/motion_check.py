# Speed over the water and nose-vs-travel angle across whole rides (see ANALYSIS.md, v18). Usage: python3 tools/motion_check.py v18
import asyncio, sys
from playwright.async_api import async_playwright
F=sys.argv[1]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
        pg = await b.new_page(viewport={'width':320,'height':240})
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        async def route(r):
            if 'three.module.js' in r.request.url: await r.fulfill(path='/tmp/three/package/build/three.module.js', content_type='application/javascript')
            else: await r.abort()
        await pg.route('https://**/*', route)
        await pg.goto(f'file:///home/claude/surfingsim/{F}.html'); await pg.wait_for_timeout(800)
        await pg.evaluate("document.getElementById('demo').click()")
        for kind in ['crumble','barrel']:
            await pg.evaluate(f"window.__surf.wave('{kind}')"); await pg.wait_for_timeout(300); await pg.evaluate("window.__surf.pause(true)")
            end=await pg.evaluate("(()=>{const r=window.__surf.ride(); return r[r.length-1].t})()")
            slow=[]; back=[]; n=0; t=0.3
            while t<end-0.3:
                await pg.evaluate(f"window.__surf.setT({t})"); await pg.wait_for_timeout(25)
                k=await pg.evaluate("[window.__kin.speed, window.__kin.noseAz, window.__kin.velAz, (window.__surf.ride().filter(f=>f.t<=%f).pop()||{}).pose]"%t)
                d=abs(((k[1]-k[2]+540)%360)-180); n+=1
                if k[0]<2.5: slow.append((round(t,1),k[0],k[3]))
                if k[0]>1.5 and d>60: back.append((round(t,1),k[0],round(d),k[3]))
                t+=0.1
            print(kind,'samples',n,'slow(<2.5m/s)',len(slow),slow[:12]); print('  nose vs travel >60deg',len(back),back[:10])
        print(errs[:3]); await b.close()
asyncio.run(main())
