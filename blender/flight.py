"""단지 비행(24 fps 장) → 48 fps + 움직임 번짐 → 양 끝을 정지 화면의 결에 맞춘 1920x1080 mp4.  python flight.py home_A,A_B [day,night,..]
거꾸로는 <이름>_rev 장을 쓴다. 결과 site/media/<시간대>/<이름>.mp4, _r.mp4"""
import sys,os,glob,time,shutil
import crisp as C, blur, torch
F='/srv/render/final2/'; W_='/srv/render/flight48/'
def go(n,looks):
    a,b=n.split('_')
    for rev in(0,1):
        d=F+n+('_rev' if rev else ''); w=W_+n+('_rev' if rev else ''); shutil.rmtree(w,ignore_errors=True); os.makedirs(w); blur.main(d,w,.5,tuple(looks)); p,q=(b,a) if rev else (a,b)
        for l in looks:
            t=time.time(); L=sorted(glob.glob(f'{w}/[0-9]*_{l}.jpg')); N=len(L); s=lambda j:max(0.,1-j/10); st=lambda k:f'{F}{k}/still_{l}.jpg'; ra,rb=C.Ref(st(p),L[0]),C.Ref(st(q),L[-1])
            def gen():
                for j,u in enumerate(C.stream(L)): x,y=s(j),s(N-1-j); yield C.mix(u,ra if x>0 else rb if y>0 else None,x if x>0 else y,.3)
            with torch.inference_mode(): c=C.write(f'{C.M}{l}/{n}'+('_r' if rev else '')+'.mp4',gen(),48,18)
            print(time.strftime('%H:%M'),n,l,'거꾸로' if rev else '앞으로',c,'장',round(time.time()-t),'초',flush=True)
for n in sys.argv[1].split(','): go(n,(sys.argv[2] if len(sys.argv)>2 else 'day,night,dusk,dawn').split(','))
