"""최종 렌더 차례(act.py 의 lane)를 잡은 뒤 명령을 돌린다: python lane_run.py morph2.py morph_kiep_leg0 all"""
import sys,os,time,fcntl,subprocess
def lane():
    while True:
        for k in range(int(os.environ.get('LANES','1'))):
            f=open('/dev/shm/kei_lane'+os.environ.get('CUDA_VISIBLE_DEVICES','1')+(f'_{k}' if k else ''),'w')
            try: fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB); return f
            except OSError: f.close()
        time.sleep(.7)
L=lane(); print(time.strftime('%H:%M'),'차례',' '.join(sys.argv[1:]),flush=True); sys.exit(subprocess.run([sys.executable,'-u',*sys.argv[1:]]).returncode)
