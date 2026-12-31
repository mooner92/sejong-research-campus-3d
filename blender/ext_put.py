"""새 바깥 화면을 페이지에 넣기: python ext_put.py [clips]   final2/<이름>/still_*.jpg → site/media, 구도 자료(scene.js) 다시 뽑기, clips 면 비행 영상도 변환"""
import os,sys,shutil,subprocess,glob
O='/srv/render/final2'; M='/srv/campus/site/media'; H=os.path.dirname(os.path.abspath(__file__)); L=('dawn','day','dusk','night'); n=0
for d in sorted(os.listdir(O)):
    if not all(os.path.exists(f'{O}/{d}/still_{l}.jpg') for l in L): continue
    for l in L:
        a,b=f'{O}/{d}/still_{l}.jpg',f'{M}/{l}/{d}.jpg'
        if not os.path.exists(b) or os.path.getmtime(a)>os.path.getmtime(b): shutil.copyfile(a,b+'.part'); os.replace(b+'.part',b); n+=1
print('화면',n,'장'); e={**os.environ,'CUDA_VISIBLE_DEVICES':'','XP':'numpy'}
print(subprocess.run([sys.executable,'export.py'],cwd=H,env=e,capture_output=True,text=True).stdout.strip().split('\n')[-1][:160])
if 'clips' in sys.argv:
    import re; T={a:float(t) for a,t in [(f'{x}_{y}',z) for x,y,z in re.findall(r"\('(\w+)','(\w+)',([\d.]+)\)",open(H+'/clips.py').read().split('TOUR=')[1].split('\n')[0])]}      # 끝 장까지 다 나온 구간만
    C=[d for d in os.listdir(O) if d in T and all(os.path.exists(f'{O}/{d}/{j:04d}_night.jpg') for j in range(int(round(T[d]*24))+1)) and not os.path.exists(f'{M}/night/{d}_r.webm')]; C or sys.exit('새 영상 없음')
    subprocess.run(['nice','-n','8',sys.executable,'encode.py',O,'24',','.join(C)],cwd=H,check=True,stdout=subprocess.DEVNULL); print('영상',C)
import manifest; manifest.write()
