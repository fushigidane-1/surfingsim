# Chest and arm angles through the game expert's top turns and re-entries, in the beach camera's frame (see ANALYSIS.md, v17).
# Usage: python3 tools/turn_profile.py v17 [crumble|barrel]  (needs playwright + chrome; three.js served locally)
import asyncio, sys, json
from playwright.async_api import async_playwright
F=sys.argv[1]; KIND=sys.argv[2] if len(sys.argv)>2 else 'crumble'
JS='''(()=>{const J=window.__dbg().J; const S=(a,b)=>a.map((v,i)=>v-b[i]), M=(a,b)=>a.map((v,i)=>(v+b[i])/2), L=a=>Math.hypot(...a), U=a=>{const l=L(a);return a.map(v=>v/l)}, X=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
 const sh=M(J.lSh,J.rSh), hip=M(J.lHip,J.rHip), right=S(J.rSh,J.lSh), up=U(S(sh,hip)), f=U(X(up,right)); const az=v=>Math.round(Math.atan2(-v[0],v[2])*180/Math.PI);
 const el=v=>Math.round(Math.asin(U(v)[1])*180/Math.PI); return [az(f), az(S(J.lWr,J.lSh))+'^'+el(S(J.lWr,J.lSh)), az(S(J.rWr,J.rSh))+'^'+el(S(J.rWr,J.rSh))];})()'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
        pg = await b.new_page(viewport={'width':400,'height':300})
        async def route(r):
            if 'three.module.js' in r.request.url: await r.fulfill(path='/tmp/three/package/build/three.module.js', content_type='application/javascript')
            else: await r.abort()
        await pg.route('https://**/*', route)
        await pg.goto(f'file:///home/claude/surfingsim/{F}.html'); await pg.wait_for_timeout(800)
        await pg.evaluate("document.getElementById('demo').click()"); await pg.evaluate(f"window.__surf.wave('{KIND}')"); await pg.wait_for_timeout(300)
        keys=await pg.evaluate("window.__surf.ride().filter(f=>f.key==='Top turn'||f.key==='Re-entry').slice(0,3).map(f=>[f.key,f.t])")
        await pg.evaluate("window.__surf.pause(true)")
        for k,T in keys:
            row=[]
            for i in range(-12,9):
                t=T+i*0.1
                await pg.evaluate(f"window.__surf.setT({t})"); await pg.wait_for_timeout(60)
                row.append(f"{i/10:+.1f}:"+'/'.join(map(str,await pg.evaluate(JS))))
            print(k, round(T,2), ' '.join(row))
        await b.close()
asyncio.run(main())
