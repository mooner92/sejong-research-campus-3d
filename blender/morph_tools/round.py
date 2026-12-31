"""앞으로 갔다가 되돌아오는 것을 이어 붙인 확인용 영상: round.py <이름> <첫 방> <다음 방> <나올 앞부분> [시간대,..]   예) KEI_leg2 KEI_2 KEI_3"""
import sys,os,glob,subprocess
O='/srv/render/morph/out/'; SM='/srv/campus/site/media/'; n,a,b,o=sys.argv[1:5]
for l in (sys.argv[5] if len(sys.argv)>5 else 'day,night,dusk').split(','):
    F=[sorted(glob.glob(f'{O}{q}/[0-9]*_{l}.jpg')) for q in(n,n+'_rev')]; s=lambda k:[f'{SM}{l}/{k}.jpg']*20; L=s(a)+F[0]+s(b)+F[1]+s(a); t=f'{o}_{l}.txt'
    open(t,'w').write(''.join(f"file '{f}'\nduration {1/48:.6f}\n" for f in L)); p=subprocess.Popen(['nice','ffmpeg','-y','-v','error','-threads','6','-f','rawvideo','-pix_fmt','rgb24','-s','1600x900','-r','48','-i','-','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',f'{o}_{l}.mp4'],stdin=subprocess.PIPE)
    from PIL import Image
    for f in L: q=Image.open(f).convert('RGB'); p.stdin.write((q if q.size==(1600,900) else q.resize((1600,900),Image.LANCZOS)).tobytes())
    p.stdin.close(); assert p.wait()==0; os.remove(t); print(l,len(L),'장',f'{o}_{l}.mp4',flush=True)
