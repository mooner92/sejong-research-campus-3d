"""소개 영상 촬영: python shoot.py 장면이름 출력폴더 [fps=48]  → 출력폴더/%05d.jpg (1920x1080)"""
import asyncio,sys,os,time
from playwright.async_api import async_playwright
H=os.path.dirname(os.path.abspath(__file__)); U=os.environ.get('U','http://127.0.0.1:12313/')
CUR="""()=>{const c=document.createElement('div');c.id='cur';c.innerHTML='<svg width="30" height="30" viewBox="0 0 24 24"><path d="M5 2.5l14.5 11.2-6.6.7 3.7 7-2.9 1.4-3.5-7.1L5 20.3z" fill="#fff" stroke="#10141c" stroke-width="1.3" stroke-linejoin="round"/></svg>';c.style.cssText='position:fixed;left:0;top:0;z-index:99;pointer-events:none;opacity:0;filter:drop-shadow(0 2px 4px rgba(0,0,0,.45))';document.body.append(c)}"""
class Cam:
    def __init__(s,g,out,fps): s.g,s.o,s.dt,s.fps,s.n,s.c=g,out,1000/fps,fps,0,(640,430)
    async def tick(s,n=1,shot=True):
        for _ in range(n):
            await s.g.evaluate('d=>__tick(d)',s.dt)
            if shot: await s.g.screenshot(path=f'{s.o}/{s.n:05d}.jpg',type='jpeg',quality=95); s.n+=1
    async def hold(s,sec): await s.tick(round(sec*s.fps))
    async def busy(s): return await s.g.evaluate("APP.busy||'moving' in document.documentElement.dataset||'boot' in document.documentElement.dataset")
    async def settle(s,shot=True,cap=14):
        for _ in range(int(cap*s.fps)):
            await s.tick(1,shot)
            if not await s.busy(): return
    async def open(s,h,t='day'):
        for k in range(6):                                     # 가끔 불러오기에서 멈춘다. 그러면 처음부터 다시 연다
            await s.g.goto('about:blank'); await s.g.goto(U+f'?t={t}#'+h); ok=False
            for _ in range(220):
                await s.tick(2,False); await s.g.wait_for_timeout(40)
                if not await s.busy(): ok=True; break
                if _%20==19: await s.g.screenshot(type='jpeg',quality=20)
            if ok: break
            print('다시 엶',h,k+1,flush=True)
        assert ok,h
        await s.g.evaluate(CUR)
        for _ in range(50): await s.tick(2,False); await s.g.wait_for_timeout(40)
        await s.ready()
    async def next(s,d=1): await s.ready(); await s.g.evaluate('d=>void APP.next(d)',d); await s.settle()
    async def go(s,k): await s.g.evaluate("k=>void APP.go(APP.LINE.find(s=>APP.key(s)===k))",k); await s.settle()
    async def ready(s):
        for _ in range(120):
            if await s.g.evaluate("[...document.querySelectorAll('#video video')].every(v=>v.readyState>=3)"): return
            await s.g.wait_for_timeout(100)
    async def show(s,on=True): await s.g.evaluate("o=>{document.querySelector('#cur').style.opacity=o?1:0}",on)
    async def move(s,x,y,sec=.6):
        n=max(2,round(sec*s.fps)); x0,y0=s.c
        for i in range(1,n+1):
            u=i/n; u=u*u*(3-2*u); a,b=x0+(x-x0)*u,y0+(y-y0)*u; await s.g.mouse.move(a,b); await s.g.evaluate("p=>{document.querySelector('#cur').style.transform=`translate(${p[0]-5}px,${p[1]-3}px)`}",[a,b]); await s.tick()
        s.c=(x,y)
    async def click(s,q):
        b=await s.g.locator(q).first.bounding_box(); await s.move(b['x']+b['width']/2,b['y']+b['height']/2,.7); await s.g.mouse.down(); await s.tick(3); await s.g.mouse.up(); await s.tick(2)
async def home(c):
    await c.open('home'); await c.hold(2.2); await c.next(); await c.hold(1.2); await c.next(); await c.hold(1.4)
async def enter(c):
    await c.open('B'); await c.show(); await c.hold(.6); await c.click('#lift button[data-k=KEI]'); await c.show(False); await c.settle(); await c.hold(3.4); await c.next(); await c.hold(1.8)
async def morph(c):
    await c.open('B/KEI/3'); await c.hold(1.4); await c.next(); await c.hold(1.6); await c.next(); await c.hold(1.2)
async def ride(c):
    await c.open('B/KEI/5'); await c.hold(1.0); await c.next(); await c.hold(3.2)
async def lobby(c):
    await c.open('A/NST/3'); await c.hold(1.0); await c.next(); await c.hold(3.0)
async def light(c):
    await c.open('home'); await c.show(); await c.hold(.6); await c.move(1010,190,.5); await c.click('#time>button'); await c.hold(.5); await c.click('#time .list button[title=노을]'); await c.hold(2.6); await c.click('#time>button'); await c.hold(.3); await c.click('#time .list button[title=밤]'); await c.show(False); await c.hold(3.0)
async def ball(c):
    await c.open('D/NYPI/1'); await c.hold(.8); await c.next(); await c.hold(9.4)
async def wave(c):
    await c.open('K/KACCC/1'); await c.hold(7.5); await c.next(); await c.hold(1.4)
async def skip(c):
    await c.open('C/KLI/1','night'); await c.hold(.8); await c.go('C/KLI/3'); await c.hold(1.2); await c.next(); await c.hold(2.8)
async def main():
    k,o=sys.argv[1:3]; fps=int(sys.argv[3]) if len(sys.argv)>3 else 48; os.makedirs(o,exist_ok=True); t=time.time()
    async with async_playwright() as p:
        b=await p.chromium.launch(channel='chromium',args=['--use-gl=angle','--use-angle=vulkan','--enable-features=Vulkan','--ignore-gpu-blocklist','--enable-gpu-rasterization']); g=await b.new_page(viewport={'width':1280,'height':720},device_scale_factor=1.5); e=[]; g.on('pageerror',lambda x:e.append(str(x)[:200])); await g.add_init_script(path=H+'/clock.js'); c=Cam(g,o,fps); await globals()[k](c); print(k,c.n,'장',round(c.n/fps,1),'초 분량, 찍는 데',round(time.time()-t),'초',e[:3] or ''); await b.close()
asyncio.run(main())
