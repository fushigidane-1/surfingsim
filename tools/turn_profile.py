# world velocity vs board nose, and chest/arms/twist, through turns (beach camera frame)
import asyncio, sys, json
from playwright.async_api import async_playwright
F=sys.argv[1]; KIND=sys.argv[2] if len(sys.argv)>2 else 'crumble'; KEY=sys.argv[3] if len(sys.argv)>3 else 'Re-entry'
JS='''(()=>{const d=window.__dbg(), J=d.J; const S=(a,b)=>a.map((v,i)=>v-b[i]), M=(a,b)=>a.map((v,i)=>(v+b[i])/2), L=a=>Math.hypot(...a), U=a=>{const l=L(a);return a.map(v=>v/l)}, X=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
 const sh=M(J.lSh,J.rSh), hip=M(J.lHip,J.rHip), right=S(J.rSh,J.lSh), up=U(S(sh,hip)), f=U(X(up,right)); const az=v=>Math.round(Math.atan2(-v[0],v[2])*180/Math.PI);
 const yawL=v=>Math.atan2(v[2],v[0])*180/Math.PI, wrap=a=>Math.round(((a+540)%360)-180);
 const k=window.__kin; return [az(f), wrap(yawL(S(J.lSh,J.rSh))-yawL(S(J.lHip,J.rHip))), k.noseAz, k.velAz, k.speed];})()'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
        pg = await b.new_page(viewport={'width':400,'height':300})
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        async def route(r):
            if 'three.module.js' in r.request.url: await r.fulfill(path='/tmp/three/package/build/three.module.js', content_type='application/javascript')
            else: await r.abort()
        await pg.route('https://**/*', route)
        await pg.goto(f'file:///home/claude/surfingsim/{F}.html'); await pg.wait_for_timeout(800)
        await pg.evaluate("document.getElementById('demo').click()"); await pg.evaluate(f"window.__surf.wave('{KIND}')"); await pg.wait_for_timeout(300)
        keys=await pg.evaluate(f"window.__surf.ride().filter(f=>f.key==='{KEY}').slice(0,2).map(f=>f.t)")
        await pg.evaluate("window.__surf.pause(true)")
        for T in keys:
            print(KEY, round(T,2), 'tau: chestAz/twist/noseAz/velAz/speed')
            for i in range(-14,20):
                await pg.evaluate(f"window.__surf.setT({T+i*0.1})"); await pg.wait_for_timeout(50)
                print(f"  {i/10:+.1f}", await pg.evaluate(JS))
        print(errs[:3]); await b.close()
asyncio.run(main())
