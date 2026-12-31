"""부동산시장정책(KRIHS_2) → 도시재생·정비(KRIHS_1): morph_krihs_leg1.py 를 거꾸로 돌리되 건물만 다르게 선다
그대로 되감으면 건물이 바닥에서 솟는다(의뢰인이 거절한 연출). 여기서는 눌러 두었던 틀이 들리며 부푼 집들이 가라앉고, 그 틀(과 수평실) 바로 밑에서 벽돌이 모퉁이부터 한 켜씩 쌓인다. 다 쌓이면 틀이 천장으로 걷히고 불이 켜지고 문이 열린다
반드시 back 을 붙여 돌린다: python morph2.py morph_krihs_leg1_rev all back   → out/KRIHS_leg1_r"""
import sys
if not {'back','serve','wait'}&set(sys.argv) and 'morph2' in sys.argv[0]: sys.exit('morph_krihs_leg1_rev 는 back 을 붙여 돌린다: python morph2.py morph_krihs_leg1_rev all back')
from morph2 import *
from morph_krihs_leg1 import K,I0,SEC,OFF,SOFT_EDGE,BACK,clock,setup,pose,front,layers
