import math
# 64 칸 격자. 윗선은 하나의 매끈한 물결, 열쇠는 빈 자리로 따낸다
WAVE="M5 14.2C11.5 19.4 20.5 18.6 29.2 13.1L35.2 9.2C43.5 4 53 4.6 59 11.6"
def key(sw=5.2,cx=32.2,ro=10.2,cy=45.4,t=(17.2,24.6),th=4.2,tl=7.6,r=.9,top=0):
    x0,x1=cx-sw/2,cx+sw/2; dy=math.sqrt(ro*ro-(sw/2)**2); p=f"M{x0:.2f} {top}V{cy-dy:.2f}A{ro} {ro} 0 1 0 {x1:.2f} {cy-dy:.2f}V{t[1]+th:.2f}"
    for y in t[::-1]: p+=f"H{x1+tl-r:.2f}a{r} {r} 0 0 0 {r} {-r}V{y+r:.2f}a{r} {r} 0 0 0 {-r} {-r}H{x1:.2f}"+(f"V{t[0]+th:.2f}" if y!=t[0] else "")
    return p+f"V{top}Z"
def mark(left,right,dot,uid,extra="",**k):
    cx=k.get('cx',32.2); K=key(**k); L=f"M5 14.2C11.5 19.4 20.5 18.6 29.2 13.1L{cx} 11.15V60H8.4A3.4 3.4 0 0 1 5 56.6Z"; R=f"M{cx} 11.15L35.2 9.2C43.5 4 53 4.6 59 11.6V56.6A3.4 3.4 0 0 1 55.6 60H{cx}Z"
    return f'<svg viewBox="0 0 64 64" aria-hidden="true"><mask id="{uid}" maskUnits="userSpaceOnUse" x="0" y="0" width="64" height="64"><path fill="#fff" d="M0 0h64v64H0z"/><path d="{K}"/></mask>{extra}<g mask="url(#{uid})"><path {left} d="{L}"/><path {right} d="{R}"/></g><circle cx="{cx}" cy="{k.get("cy",45.4)}" r="{k.get("ri",4.1)}" {dot}/></svg>'
A=lambda u:mark('fill="#fff" fill-opacity=".62"','fill="#fff"','fill="#fff"',u)
B=lambda u:mark('fill="#58b4ff"','fill="#2f62d9"','fill="#58b4ff"',u)
G='<defs><linearGradient id="{0}l" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#8fd3ff"/><stop offset="1" stop-color="#3f9bf5"/></linearGradient><linearGradient id="{0}r" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#3a6fe8"/><stop offset="1" stop-color="#1c3f9f"/></linearGradient></defs>'
C=lambda u:mark(f'fill="url(#{u}l)"',f'fill="url(#{u}r)"','fill="#8fd3ff"',u,G.format(u))
if __name__=='__main__':
    M='file:///srv/media/'
    row=lambda n,F:''.join(f'<div class="c" style="background-image:url({M}{b})"><span style="width:200px">{F(n+str(i)+"a")}</span><span style="width:30px">{F(n+str(i)+"b")}</span><b><span style="width:26px">{F(n+str(i)+"c")}</span>세종국책연구단지</b></div>' for i,b in enumerate(('day/s/A.jpg','night/s/KEI_4.jpg','dusk/s/home.jpg')))
    open('v.html','w').write('<style>@font-face{font-family:P;src:url(file:///srv/campus/site/fonts/PretendardVariable.woff2);font-weight:45 920}body{margin:0;font-family:P;color:#fff;display:grid;grid-template-columns:repeat(3,460px);gap:6px;background:#111}.c{height:250px;display:flex;align-items:center;gap:18px;padding:0 20px;background-size:cover;position:relative}.c span{display:inline-block}.c svg{display:block;width:100%}b{position:absolute;left:270px;top:26px;display:flex;gap:9px;align-items:center;font-size:17px;font-weight:680;letter-spacing:-.02em;text-shadow:0 1px 3px #0007}</style>'+row('a',A)+row('b',B)+row('c',C))
