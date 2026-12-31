"""찍은 장면으로 움직이는 그림(webp)과 소개 영상(mp4)을 만든다: python cut.py webp|reel"""
import subprocess,sys,os,glob
O='/srv/render/film/'; D='/home/me/sejong-research-campus-3d/docs/media/'
def ff(*a): subprocess.run(['nice','-n','8','ffmpeg','-v','error','-y','-threads','8',*a],check=True)
# 이름: (장면, 시작 초, 길이 초, 너비, 초당 장 수, 화질)
W={'ride':('ride',.5,5.4,1280,24,82),'enter':('enter',.9,7.2,1280,24,78),'morph':('morph',.9,8.0,1200,24,74),'lobby':('lobby',.5,5.8,1280,24,80),'ball':('ball',3.0,9.2,1000,24,84),'wave':('wave',.2,7.0,1000,24,84),'light':('light',.5,8.6,1280,24,84)}
def webp(k):
    s,a,t,w,f,q=W[k]; o=f'{D}{k}.webp'
    while True:
        ff('-framerate','48','-start_number',str(round(a*48)),'-i',f'{O}{s}/%05d.jpg','-t',str(t),'-vf',f'fps={f},scale={w}:-2:flags=lanczos','-c:v','libwebp_anim','-lossless','0','-q:v',str(q),'-compression_level','5','-preset','picture','-loop','0','-an',o)
        z=os.path.getsize(o)/1e6; print(k,w,q,f'{z:.1f}MB',flush=True)
        if z<9.6: return
        q-=9
        if q<45: w=int(w*.88)//2*2; q=62
def reel():
    L=['home','enter','morph','ride','ball','wave','light','lobby','skip']; X=.5; N=[len(glob.glob(f'{O}{s}/*.jpg'))/48 for s in L]; I=[]; F=''
    for s in L: I+=['-framerate','48','-i',f'{O}{s}/%05d.jpg']
    p='0:v'; t=N[0]
    for i in range(1,len(L)): F+=f'[{p}][{i}:v]xfade=transition=fade:duration={X}:offset={t-X:.3f}[x{i}];'; t+=N[i]-X; p=f'x{i}'
    F+=f'[{p}]fade=in:0:20,fade=out:st={t-.8:.3f}:d=0.8,format=yuv420p[o]'; ff(*I,'-filter_complex',F,'-map','[o]','-c:v','libx264','-preset','slow','-crf','20','-maxrate','7M','-bufsize','14M','-movflags','+faststart',f'{D}reel.mp4'); print(f'소개 영상 {t:.0f}초',os.path.getsize(D+'reel.mp4')//10**6,'MB')
if __name__=='__main__': reel() if sys.argv[1]=='reel' else [webp(k) for k in (sys.argv[2:] or W)]
