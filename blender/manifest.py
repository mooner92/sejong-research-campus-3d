"""site/media 에 있는 화면과 영상 목록 → manifest.js (페이지는 이 목록에 있는 것만 연다)"""
import os,json,sys
M='/srv/campus/site/media'; A='/srv/campus/data/acts_live/'; L=('dawn','day','dusk','night')
def write():
    S=sorted(f[:-4] for f in os.listdir(M+'/day') if f.endswith('.jpg') and all(os.path.exists(f'{M}/{l}/{f}') for l in L)); C=sorted(f[:-4] for f in os.listdir(M+'/day') if f.endswith('.mp4') and not f.endswith(('_r.mp4','.part.mp4')) and all(os.path.exists(f'{M}/{l}/{f}') for l in L))
    j={'stills':S,'clips':C,'acts':{}}
    for c in C:
        a=A+c.replace('_loop','_')+'.json'
        if '_loop' in c and os.path.exists(a): j['acts'][c]=json.load(open(a))['box']
    t='window.MEDIA='+json.dumps(j)+';\n'; f=M+'/manifest.js'
    if not os.path.exists(f) or open(f).read()!=t: open(f+'.part','w').write(t); os.replace(f+'.part',f); print('목록 갱신',len(S),len(C),flush=True)
def small(n=60):
    """화면 크기에 맞춘 그림(1920 너비, 살짝 또렷하게) media/<시간대>/s/. 큰 그림이 새로 들어오면 다시 만든다. 한 번에 n 장까지"""
    from PIL import Image,ImageFilter
    for l in L:
        os.makedirs(f'{M}/{l}/s',exist_ok=True)
        for f in sorted(os.listdir(f'{M}/{l}')):
            a,b=f'{M}/{l}/{f}',f'{M}/{l}/s/{f}'
            if not f.endswith('.jpg') or os.path.exists(b) and os.path.getmtime(b)>=os.path.getmtime(a): continue
            if n<=0: return
            n-=1; Image.open(a).convert('RGB').resize((1920,1080),Image.LANCZOS).filter(ImageFilter.UnsharpMask(.8,45,1)).save(b+'.part','JPEG',quality=90,subsampling=0,optimize=True,progressive=True); os.replace(b+'.part',b)
if __name__=='__main__':
    import time; end=time.time()+float(sys.argv[1])*3600 if len(sys.argv)>1 else 0; write(); small()
    while time.time()<end: time.sleep(45); write(); small()
