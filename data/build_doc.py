"""확정된 조직 자료 → 읽는 문서(HTML 한 파일)"""
import json,re,html
R='/srv/campus/'; I={}; X=[]
for b in 'ABCDN':
    d=json.load(open(f'{R}data/org/{b}.json')); d=d.get('result',d); X+=d.get('extra') or []
    for i in d['institutes']:
        if i['key']!='KACCC': i['b']=b; I[i['key']]=i
e=html.escape; A=lambda u,t:f'<a href="{e(u)}">{e(t)}</a>' if u else e(t)
B={'A':'A동 연구지원동','N':'단지 밖','B':'B동 과학인프라동','C':'C동 경제정책동','D':'D동 사회정책동'}
FL={'NRC':'3, 4, 8, 9층','NST':'5~7층','KDI':'남세종로 263','KRIHS':'국책연구원로 5','KIPF':'시청대로 336','KLRI':'국책연구원로 15','EPIS':'국책연구원5로 19','KEI':'8~11층','STEPI':'5~7층','KOTI':'G층(지하 1층)~4층','KIEP':'G~4층','KIET':'8~11층','KLI':'5~7층','KIHASA':'1~5층','NYPI':'6~7층','KRIVET':'8~12층'}
AS={'EPIS':'공식 누리집 조직도, 2026년 8월 4일 개정 직제규정시행규칙과 일치','NRC':'2026년 1월 12일 시행 직제규정과 일치','NST':'홈페이지 조직도','KDI':'2026년 8월 1일 개편을 반영한 조직도','KRIHS':'홈페이지 조직도','KIPF':'홈페이지 조직도','KLRI':'홈페이지 조직도','KEI':'2026년 8월 3일 시행 직제규정과 일치','STEPI':'2026년 6월 12일 조직도','KOTI':'2026년 6월 16일 개정 규칙과 일치','KIEP':'2026년 1월 1일 시행 직제규정과 일치','KIET':'2026년 9월 2일 조직도와 일치','KLI':'2026년 10월 16일 개정 직제규정과 일치','KIHASA':'조직도에 날짜 표기 없음','NYPI':'2026년 7월 리플릿과 일치','KRIVET':'2026년 6월 10일 업데이트'}
NOTE={'EPIS':'연구원이 아니라 농업 분야의 교육·정보화·홍보를 맡은 공공기관입니다. 귀농귀촌종합센터는 누리집에 서울 aT센터로 안내되어 있습니다. 2026년 12월 이사회에 직제 개정안이 올랐다가 다시 논의하기로 해서, 2027년 1월에 조직도를 다시 확인해야 합니다.','NST':'감사단은 세종시 가름로 143에, 국가과학AI연구센터는 대전에 있습니다. K문샷추진지원단은 채용 공고에 집현동 근무로 적혀 있습니다.','KDI':'부서별 층은 공식 자료에서 찾지 못했습니다. 금융정책연구실, 부동산연구팀, 교육·노동혁신연구팀은 2026년 8월에 새로 생겼습니다.','KLRI':'보고서에는 담당 팀이 적혀 있지 않아, 조직 안내의 담당 분야로 이어 붙였습니다.','KIET':'층은 공식 주소에 없어 내부 확인을 따랐습니다. 2027년 1월 1일자로 본부 체제로 바뀝니다. 12월 29일에 올라온 인사발령에 산업미래정책본부, 전략산업연구본부, 산업전환연구본부, 경제안보·통상연구본부, 지역경제연구본부가 나옵니다. 아래는 개편 전 조직이며, 새 조직도가 올라오면 바꿔야 합니다.',
 'KEI':'국가기후위기적응센터는 단지 밖 별관(한누리대로 411, KT&G 세종타워A 5층)에 있습니다.','KIHASA':'부설육아정책연구소는 서울(중구 소공로 70)에 있습니다.','NYPI':'보고서 10건 가운데 7건은 목록에만 올라 있고 원문은 2027년 1~3월에 공개될 예정입니다.',
 'KOTI':'층은 공식 주소에 없어 내부 확인을 따랐습니다. 교통빅데이터연구본부는 국가교통DB 누리집에 B동 1층으로 적혀 있습니다.',
 'KIEP':'층은 공식 주소에 없어 내부 확인을 따랐습니다. 가운데 5~7층은 한국노동연구원, 맨 위는 산업연구원입니다.','KRIVET':'2026년 1월 브로슈어는 연구분야 묶음이 지금 조직도와 다릅니다. 더 최신인 조직도를 따랐습니다.'}
SK=re.compile('위원회|부원장$|최고지도자과정|Academy Council|협의회|정책네트워크')
def tree(i):
    U=[u for u in i['units'] if (u['kind']!='지원' or i['key'] in('NRC','NST')) and not SK.search(u['name'])]; N={u['name'] for u in U}; C={}
    for u in U: C.setdefault(u['parent'],[]).append(u)
    def sub(n): return ''.join(f'<li><b>{e(u["name"])}</b>{" "+A(u["dutySource"],u["duty"]) if 0 else ("<span>"+e(u["duty"])+"</span>" if u["duty"] else "")}{("<ul>"+sub(u["name"])+"</ul>") if u["name"] in C else ""}</li>' for u in C.get(n,[]))
    out=''
    for u in U:
        if u['parent'] in N: continue
        out+=f'<div class="u"><h4>{e(u["name"])}</h4>'+(f'<p>{e(u["duty"])}</p>' if u['duty'] else '')+(f'<ul>{sub(u["name"])}</ul>' if u['name'] in C else '')+'</div>'
    sup=[] if i['key'] in('NRC','NST') else [u['name'] for u in i['units'] if u['kind']=='지원']
    return out+(f'<p class="sup">지원 조직: {e(", ".join(sup))}</p>' if sup else '')
import glob
PB={}
for f in sorted(glob.glob(R+'data/pubs/*.json')):
    d=json.load(open(f))
    for q in d['rooms'] if isinstance(d,dict) else d: PB.setdefault(q['key'],[]).append(q)
def pubs(k):
    if k not in PB: return ''
    return '<h4 class="r">연구실별 논문과 발간물</h4>'+''.join(f'<p class="pu"><b>{e(q["unit"])}</b></p><ul class="rep">'+''.join(f'<li>{A(p["url"],p["title"])}<span>{e(", ".join(v for v in(str(p["year"])[:4],p["kind"],p["what"],"담당 부서 표기 없음(기관 자료)" if p["level"]=="기관" else "") if v))}</span></li>' for p in q['pubs'])+'</ul>' for q in PB[k]+(PB.get('KACCC',[]) if k=='KEI' else []))
def card(k,i):
    r=''.join(f'<li>{A(x["url"],x["title"])}<span>{e(", ".join(v for v in(str(x["year"])[:4],x["unit"],"원문 공개 예정" if "공개 예정" in x["kind"] else "") if v))}</span></li>' for x in i['reports'])
    return f'''<section id="{k}"><h3>{e(i["official"])}</h3><p class="lead">{e(i["mission"])}</p>
<dl><dt>위치</dt><dd>{B[i["b"]]} {FL[k]} ({A(i["addressSource"],"출처")})</dd><dt>기준</dt><dd>{AS[k]}. {A(i["orgUrl"],"공식 조직도")}, 2026년 12월 {30 if i["b"]=="N" else 29}일 확인</dd><dt>연구 주제</dt><dd>{e(", ".join(i["research"]))}</dd></dl>
{f'<p class="note">{e(NOTE[k])}</p>' if k in NOTE else ''}<div class="units">{tree(i)}</div>{pubs(k)}<h4 class="r">기관의 최근 보고서</h4><ul class="rep">{r}</ul>
</section>'''
def tops(i):
    U=[u for u in i['units'] if (u['kind']!='지원' or i['key'] in('NRC','NST')) and not SK.search(u['name'])]; N={u['name'] for u in U}; T=[u['name'] for u in U if u['parent'] not in N and not u['name'].endswith('TF')]; return ', '.join(T)
K=['NRC','NST','KEI','STEPI','KOTI','KIEP','KIET','KLI','KIHASA','NYPI','KRIVET','KRIHS','KIPF','KLRI','KDI','EPIS']
rows=''.join(f'<tr><th><a href="#{k}">{e(I[k]["official"])}</a><small>{"" if I[k]["b"]=="N" else I[k]["b"]+"동 "}{FL[k]}</small></th><td>{e(tops(I[k]))}</td></tr>' for k in K)
css='''*{box-sizing:border-box;margin:0}body{font:400 16px/1.7 Pretendard,"Apple SD Gothic Neo","Malgun Gothic","Noto Sans KR",sans-serif;color:#17212b;background:#fff;word-break:keep-all;padding:clamp(20px,5vw,64px) clamp(18px,5vw,40px) 96px}
main{max-width:860px;margin:auto}h1{font-size:clamp(28px,5vw,42px);line-height:1.2;letter-spacing:-.04em;font-weight:750}.sub{margin-top:10px;color:#51606d}
h2{font-size:26px;letter-spacing:-.03em;margin:64px 0 8px;font-weight:720}h3{font-size:24px;letter-spacing:-.03em;font-weight:720}h4{font-size:17px;font-weight:680;letter-spacing:-.02em}a{color:#0b5c94;text-underline-offset:3px}
.top{margin:28px 0 0;padding:0;list-style:none}.top li{padding:12px 0;border-top:1px solid #dde2e6}.top b{display:block}
table{width:100%;border-collapse:collapse;margin-top:16px}th,td{padding:14px 0;border-top:1px solid #dde2e6;vertical-align:top;text-align:left}th{width:210px;padding-right:20px;font-weight:640}th small{display:block;font-weight:450;font-size:14px;color:#51606d}
section{padding:36px 0 8px;border-top:2px solid #17212b;margin-top:36px}.lead{margin-top:6px}dl{display:grid;grid-template-columns:88px 1fr;gap:4px 12px;margin-top:16px;font-size:15px}dt{color:#51606d}
.note{margin-top:18px;padding:14px 16px;background:#fff4d9;border-radius:4px}.units{margin-top:20px}.u{padding:14px 0;border-top:1px solid #dde2e6}.u p{color:#3b4853}.u ul{padding:0 0 0 18px;margin-top:6px}.u li{margin-top:5px}.u li b{font-weight:620}.u li span{display:block;font-size:15px;color:#51606d}
.sup{padding:14px 0;border-top:1px solid #dde2e6;font-size:15px;color:#51606d}.r{margin-top:22px}.rep{list-style:none;padding:0;margin-top:6px}.rep li{padding:9px 0;border-top:1px solid #edf0f2}.pu{margin-top:14px}.rep span{display:block;font-size:14px;color:#51606d}
details{margin-top:18px;font-size:14px;color:#51606d}summary{cursor:pointer;min-height:32px}details li{margin-top:8px;overflow-wrap:anywhere}
@media(max-width:620px){th,td{display:block;width:auto}td{border:0;padding-top:0}dl{grid-template-columns:1fr;gap:0}dd{margin-bottom:8px}}@media print{details{display:none}section{break-inside:auto}}'''
h=f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>세종국책연구단지 기관별 연구조직</title><style>{css}</style></head><body><main>
<h1>세종국책연구단지와 이웃 연구기관의 연구조직</h1><p class="sub">2026년 12월 29~30일 확인. 각 기관 공식 홈페이지의 현행 조직도 기준입니다.</p>
<ul class="top"><li><b>산업연구원은 1월 1일에 조직이 바뀝니다.</b>2027년 1월 1일자 개편이 인사발령으로 확인됐습니다. 새 조직도가 올라오면 이 문서와 페이지를 고쳐야 합니다.</li>
<li><b>단지 밖에 있는 조직도 있습니다.</b>한국환경연구원의 국가기후위기적응센터는 세종시 한누리대로 별관에, 한국보건사회연구원의 부설육아정책연구소는 서울에 있습니다. 국가과학기술연구회의 감사단은 세종시 가름로에, 국가과학AI연구센터는 대전에 있습니다. 대외경제정책연구원과 산업연구원의 해외 사무소도 목록에 들어 있습니다.</li>
<li><b>세 기관의 층은 공식 주소가 아니라 내부 확인을 따랐습니다.</b>한국교통연구원(G~4층), 대외경제정책연구원(G~4층), 산업연구원(8~11층)입니다.</li>
<li><b>나머지 기관의 1월 개편은 공지를 찾지 못했습니다.</b>개편이 없다고 확인된 것은 아니니 1월 초에 한 번 더 봐야 합니다. 한국환경연구원의 기후에너지환경교육연구단은 소개 글에 적힌 운영 기간이 2026년 12월 31일까지여서 함께 확인해야 합니다.</li></ul>
<h2>한눈에 보기</h2><table>{rows}</table>
{"".join(f"<h2>{B[b]}</h2>"+"".join(card(k,I[k]) for k in K if I[k]["b"]==b) for b in "ABCDN")}
<h2>확인 방법</h2><p>두 조사자가 서로 결과를 보지 않고 공식 조직도를 읽었고, 심사자가 원문을 다시 열어 다른 점을 확정했습니다. 조직도에서 확인되지 않는 이름은 넣지 않았습니다. 하는 일은 공식 규정과 소개 글을 줄여 옮겼고, 공식 설명이 없으면 비웠습니다. 연구실별 발간물은 담당 부서가 적힌 자료는 그대로, 적혀 있지 않으면 저자의 현재 소속이나 부서의 담당 업무를 보고 연결했습니다. 링크는 모두 열어 확인했습니다.</p></main></body></html>'''
open(R+'data/세종국책연구단지_기관별_연구조직.html','w').write(h); print(len(h))
