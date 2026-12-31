"""렌더 프레임 → 페이지용 영상/정지화면. <클립>_rev 폴더가 있으면 거꾸로 갈 때 그것을 쓴다. python encode.py <프레임 폴더> [입력fps] [클립,..]  : 시간대별 정방향·역방향 webm(AV1)+mp4(H.264)"""
import sys,os,glob,subprocess,json,shutil
from concurrent.futures import ThreadPoolExecutor
SRC,FPS=sys.argv[1],float(sys.argv[2]) if len(sys.argv)>2 else 30; ONLY=sys.argv[3].split(',') if len(sys.argv)>3 else None; M='/srv/campus/site/media'; LOOK=['dawn','day','dusk','night']; Q=os.environ.get('Q','30')
def SHARP(f):
    """1920 보다 작게 렌더한 장은 1920 으로 늘리고 가장자리를 살려, 큰 화면에서도 정지 화면과 같은 선명도로 보이게 한다"""
    from PIL import Image
    return 'scale=1920:1080:flags=lanczos,cas=0.5,' if Image.open(f).width<1900 else ''
def enc(a):
    c,l,rev=a; F=sorted(glob.glob(f'{SRC}/{c}/[0-9]*_{l}.jpg')); F=(sorted(glob.glob(f'{SRC}/{c}_rev/[0-9]*_{l}.jpg')) or F[::-1]) if rev else F; FPS=globals()['FPS']
    if '_loop' in c: FPS=24                                                              # 동작 영상은 처음과 끝이 저절로 이어진다(act.py)
    o=f'{M}/{l}/{c}'+('_r' if rev else ''); t=f'/dev/shm/kei_enc_{c}_{l}_{rev}.txt'
    import fcntl; LK=open(t+'.lock','w'); fcntl.flock(LK,fcntl.LOCK_EX)                     # 같은 영상을 두 곳에서 동시에 쓰면 파일이 깨진다
    open(t,'w').write(''.join(f"file '{f}'\nduration {1/FPS:.6f}\n" for f in F)); base=['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',t,'-vf',f'fps={max(FPS,24):g},{SHARP(F[0])}format=yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709']
    for x in(['-c:v','libsvtav1','-preset','8','-crf',Q,'-g','300' if '_loop' in c else '24','-threads','6',o+'.part.webm'],['-c:v','libx264',*([] if '_loop' in c else ['-g','24']),'-preset','medium','-crf',os.environ.get('H','18'),'-threads','6','-movflags','+faststart',o+'.part.mp4'])[1 if os.environ.get('MP4') else 0:]: subprocess.run(base+x,check=True,stderr=subprocess.DEVNULL if 'libsvtav1' in x else None)
    for e in('.webm','.mp4'):
        if not os.path.exists(o+'.part'+e): continue
        r=subprocess.run(['ffmpeg','-v','error','-threads','2','-i',o+'.part'+e,'-f','null','-'],capture_output=True,text=True)
        if r.stderr.strip() or r.returncode: os.remove(o+'.part'+e); raise RuntimeError('깨진 영상 '+o+e+' '+r.stderr[:120])       # 끝까지 풀어 보고 멀쩡한 것만 내놓는다
        os.replace(o+'.part'+e,o+e)
    os.remove(t)
if __name__=='__main__':
    C=[c for c in sorted(os.listdir(SRC)) if not c.endswith(('_rev','_still')) and glob.glob(f'{SRC}/{c}/[0-9]*_day.jpg') and(not ONLY or c in ONLY)]; [os.makedirs(f'{M}/{l}',exist_ok=True) for l in LOOK]
    with ThreadPoolExecutor(4) as p: list(p.map(enc,[(c,l,r) for c in C for l in LOOK for r in((0,) if '_loop' in c else (0,1))]))
    for c in [q for q in C if '_loop' not in q]:                                            # 정지 화면이 따로 없으면 클립 양 끝 프레임을 쓴다
        for l in LOOK:
            F=sorted(glob.glob(f'{SRC}/{c}/[0-9]*_{l}.jpg')); p=c.split('_'); e=(f'{p[0]}_{int(p[1][3:])}',f'{p[0]}_{int(p[1][3:])+1}') if p[1].startswith('leg') else(None,p[0]+'_0') if p[1]=='in' else(p[0],p[1])
            for n,f in zip(e,(F[0],F[-1])):
                if n and not os.path.exists(f'{M}/{l}/{n}.jpg'): shutil.copy(f,f'{M}/{l}/{n}.jpg')
    json_={'stills':sorted(f[:-4] for f in os.listdir(M+'/day') if f.endswith('.jpg')),'clips':sorted(f[:-5] for f in os.listdir(M+'/day') if f.endswith('.webm') and not f.endswith(('_r.webm','.part.webm')))}; A='/srv/campus/data/acts_live/'; json_['acts']={c:json.load(open(A+c.replace('_loop','_')+'.json'))['box'] for c in json_['clips'] if '_loop' in c and os.path.exists(A+c.replace('_loop','_')+'.json')}; open(M+'/manifest.js','w').write('window.MEDIA='+json.dumps(json_)+';\n'); print(json_)
