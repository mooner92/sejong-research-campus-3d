"""AI모빌리티(KOTI_1) → 광역·도시교통(KOTI_0): morph_koti_leg0.py 를 거꾸로 돌리되 차만 따로 움직인다
차가 뒷걸음질로 사라지면 어색하므로, 회전대가 차를 나가는 쪽으로 돌려 세우고 차는 앞을 보고 왼쪽 안쪽으로 달려 나간다(안무 본문의 OUT_, C.back 일 때).
나머지는 같은 길을 되짚는다: 거리 화면이 펴지며 벽으로 돌아가 도시 화면이 되고, 차선 둘이 모여 한 길이 되어 뒤집히며 천장으로 걷혀 올라가고, 덮개가 열려 도시 탁자가 올라온다
반드시 back 을 붙여 돌린다: python morph2.py morph_koti_leg0_rev all back   → out/KOTI_leg0_r"""
import sys
if not {'back','serve','wait'}&set(sys.argv) and 'morph2' in sys.argv[0]: sys.exit('morph_koti_leg0_rev 는 back 을 붙여 돌린다: python morph2.py morph_koti_leg0_rev all back')
from morph2 import *
from morph_koti_leg0 import K,I0,SEC,OFF,SOFT_EDGE,clock,setup,pose,dist
BACK=Keys((0,0),(2.375,1,LIN))
