"""물 → 대기, 거꾸로 넘길 때. 안무는 morph_kei_leg1.py 의 back_ 갈래를 쓴다
  python morph2.py morph_kei_leg1_rev all back        (back 을 꼭 붙인다. 결과는 KEI_leg1_r)
단순히 거꾸로 돌리면 비와 장막이 위로 오르고 바람이 송풍기로 빨려 들어간다. 여기서는 비가 그치고 물이 줄을 타고 천장으로 올라 바람에 실려 나가며, 장막과 하구의 물은 계속 아래로 흐르고, 벽의 눈이 열려 송풍기가 다시 바람을 앞으로 내보낸다. 도시와 유역이 물 밑에서 바뀌는 것은 같다"""
from morph_kei_leg1 import *
K='KEI'; I0=1; SEC=2.7; OFF=(17.,0.)
