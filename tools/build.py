#!/usr/bin/env python3
"""우간다 한인교회 홈페이지 생성기.

content/posts.json(네이버 블로그에서 옮겨 온 글)을 읽어 정적 HTML을 만듭니다.
사용법: python3 tools/build.py
"""
import json, os, re, html
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POSTS = json.load(open(os.path.join(ROOT, "content/posts.json"), encoding="utf-8"))
PHOTO = "assets/photos/"
BLOG = "https://blog.naver.com/ugandakc"
import hashlib
def _ver(rel):
    return hashlib.md5(open(os.path.join(ROOT, rel), "rb").read()).hexdigest()[:8]
CSSV, JSV = _ver("assets/css/style.css"), _ver("assets/js/site.js")

CHURCH = {
    "name": "우간다 한인교회",
    "en": "Uganda Korean Church",
    "pastor": "오성욱 목사",
    "phone": "+256-772-303437",
    "phone_local": "0772-303437",
    "pobox": "P.O.Box 27092, Kampala, Uganda",
    "area": "캄팔라 루보와(Lubowa) 지역",
    "motto": ["은혜의 샘이 넘치는 아름다운 교회", "사랑과 기쁨을 주는 행복한 교회", "내일을 내다보는 희망찬 교회"],
}

WORSHIP = [  # 2018년도 예배안내 글 기준
    ("주일예배", "주일 오전 11시"),
    ("가정예배", "가정마다 자유롭게"),
    ("성경읽기", "매일 자유롭게"),
    ("유·초등부 예배", "주일 오전 11시"),
    ("중·고등부 모임", "주일 오후 1시"),
    ("청년부", "주일 오후 1시 · 토요 성경모임"),
    ("찬양팀", "주일 오후 2시"),
    ("한글학교", "토요일 오전 9시"),
]

ANNUAL = [  # 2018 연간계획표 글을 월별로 정리
    ("1월", "신년예배(1월 1일 11시, 성찬식) · 설립감사예배(둘째 주일) · 구역헌신예배 · 구역별 대심방"),
    ("2월", "새벽기도회 · 구역헌신예배 · 구역별 대심방"),
    ("3월", "새벽기도회 · 구역헌신예배 · 전도회 헌신예배(셋째 주일, 강사 초청) · 부활절 특별기도회(마지막 주간)"),
    ("4월", "새벽기도회 · 부활절(첫째 주일, 성례식) · 구역헌신예배"),
    ("5월", "새벽기도회 · 찬양대 헌신예배 · 어린이주일 · 어버이주일(만 61세 이상 어르신 선물)"),
    ("6월", "새벽기도회 · 제직부서 헌신예배 · 임직투표 공동의회(안수집사·권사)"),
    ("7월", "새벽기도회 · 제직부서 헌신예배 · 여름성경학교 · 중고등부·청년부 수련회"),
    ("8월", "새벽기도회 · 제직부서 헌신예배"),
    ("9월", "새벽기도회 · 제직부서 헌신예배 · 임직식(셋째 주일)"),
    ("10월", "새벽기도회 · 제직부서 헌신예배 · 친선체육대회(한인 선교사 초청)"),
    ("11월", "새벽기도회 · 추수감사주일(성례식) · 직원 임명 · 제직헌신예배 · 예결산 공동의회"),
    ("12월", "새벽기도회 · 구역헌신예배 · 성탄절 발표회(24일) · 성탄절예배(25일 11시)"),
]

HISTORY = [  # 우간다한인교회 역사 글
    ("2000.01", "설립예배", "부남와야 MEN 선교부 교실을 빌려 선교사 가정과 성도들이 첫 예배를 드림. 정영현 목사 초대 목사로 시무", True),
    ("2000.10", "정영현 목사 사면, 유건종 목사 임시목사 부임 및 사면", "", False),
    ("2001.01", "선교사 봉사체제로 교회 운영", "2~4개월씩 임시목사: 배상호·박일규·권오학·이정식 목사", False),
    ("2001.12", "한인교회 협력위원회 발족", "", False),
    ("2002.07", "오성욱 목사 담임목사 부임", "7월 1일 부임, 7월 7일 루바가 지역으로 교회 이전", True),
    ("2002.09", "수요예배 개설, 한국학교 수업을 한인교회에서 시작", "", False),
    ("2004.02", "금요기도회 개설", "", False),
    ("2004.08", "담임목사 위임식 및 성전 기공예배", "", True),
    ("2006.06", "교회 담장 공사 시작", "", False),
    ("2007.01", "예배당 기초공사 시작", "", False),
    ("2007.05", "부칼리 섬 선교 시작, 진료소 건축 시작", "", False),
    ("2007.08", "입당예배", "", True),
    ("2008.01", "찬양대 조직, 목사관 완공", "", False),
    ("2008.02", "한인교회 헌당식", "", True),
    ("2009.11", "부칼리 섬 진료소 완공예배", "", False),
    ("2012.03", "교육관 기공예배", "", False),
    ("2012.10", "교육관 완공예배", "", True),
]

CAT = {"12": "교회 행사", "21": "부서·모임", "13": "선교 사역", "16": "우간다 생활", "17": "단기선교 안내",
       "18": "여행", "19": "교육", "1": "교회 안내", "6": "교회 안내", "7": "교회 안내", "8": "교회 안내",
       "9": "교회 안내", "20": "교회 안내"}

def mission_group(p):
    t = p["title"]
    if re.search("정수기|우물", t): return "water"
    if re.search("의료|헬스케어|부칼리|부카야|선교봉사|선교지 가는|현지학교|단기 선교팀", t): return "medical"
    return "share"

MISSIONS = [
    ("medical", "의료 선교", "빅토리아 호수의 섬마을과 지역 교회를 찾아가 진료하고 약을 나눕니다. 2009년 부칼리 섬에 진료소를 세웠습니다.", "221314690536_01.jpg"),
    ("water", "물 사역", "장애인 가정, 국립병원 무료 병동, 호숫가 마을에 정수기를 보급하고 물이 먼 마을에 우물을 팝니다.", "220681500150_01.jpg"),
    ("island", "섬 선교", "부칼리 섬과 부카야 섬에 진료소·교회·공동 화장실을 세우고 정기적으로 방문합니다.", "221214328446_01.jpg"),
    ("share", "이웃 나눔", "성탄 선물 나눔, 어르신 신발 선물, 바자회 수익금 전달로 이웃과 선교사님을 돕습니다.", "221164798546_01.jpg"),
]


POPUP = r'''
<dialog id="xmas" aria-labelledby="xmas-title">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@1,500&display=swap">
<style>
#xmas{border:0;padding:0;background:transparent;width:min(92vw,400px);max-width:400px;max-height:94vh;overflow:visible;color:#F4ECDB}
#xmas::backdrop{background:rgba(6,18,14,.72);backdrop-filter:blur(4px)}
#xmas .xc{position:relative;padding:14px;border-radius:4px;background:
 radial-gradient(120% 70% at 50% 0%,#1C4A3B 0%,#10352B 45%,#0A261E 100%);
 box-shadow:0 2px 0 rgba(255,255,255,.04) inset,0 40px 90px rgba(0,0,0,.55);overflow:hidden;
 animation:xin .7s cubic-bezier(.2,.8,.2,1) both}
@keyframes xin{from{opacity:0;transform:translateY(14px) scale(.98)}to{opacity:1;transform:none}}
#xmas .xf{position:relative;border:1px solid rgba(201,164,92,.75);padding:6px}
#xmas .xi{position:relative;border:1px solid rgba(201,164,92,.35);padding:26px 26px 22px;text-align:center}
#xmas canvas{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
#xmas .xart{display:block;margin:0 auto;width:210px;height:auto;overflow:visible}
#xmas .xstar{transform-origin:105px 34px;animation:tw 4.5s ease-in-out infinite}
@keyframes tw{0%,100%{opacity:.85}50%{opacity:1}}
#xmas .xen{margin:6px 0 0;font-family:"Cormorant Garamond",Georgia,serif;font-style:italic;font-weight:500;font-size:2.7rem;line-height:1.05;letter-spacing:.01em;
 background:linear-gradient(100deg,#B8893B 0%,#F1DDA6 38%,#C9A45C 60%,#EBD39A 85%);-webkit-background-clip:text;background-clip:text;color:transparent}
#xmas h2{margin:8px 0 0;font-family:"Noto Serif KR",serif;font-weight:500;font-size:1.06rem;letter-spacing:.12em;color:#F4ECDB}
#xmas .xv{margin:14px auto 0;max-width:290px;font-family:"Noto Serif KR",serif;font-size:.8rem;line-height:1.75;color:rgba(244,236,219,.66)}
#xmas .xv cite{display:block;margin-top:2px;font-style:normal;font-size:.72rem;letter-spacing:.08em;color:rgba(201,164,92,.85)}
#xmas .xd{display:flex;align-items:center;gap:12px;margin:20px 10px 18px;color:#C9A45C;font-size:.7rem}
#xmas .xd:before,#xmas .xd:after{content:"";flex:1;height:1px;background:linear-gradient(90deg,transparent,rgba(201,164,92,.8),transparent)}
#xmas .xl{font-size:.78rem;font-weight:600;letter-spacing:.3em;text-indent:.3em;color:#C9A45C}
#xmas .xdate{margin-top:8px;font-family:"Noto Serif KR",serif;font-weight:600;font-size:1.5rem;color:#FBF6EA}
#xmas .xtime{margin-top:2px;font-family:"Noto Serif KR",serif;font-size:1.15rem;color:#E6CB8E}
#xmas .xp{margin:10px 0 0;font-size:.86rem;line-height:1.6;color:rgba(244,236,219,.72)}
#xmas .xa{display:flex;gap:10px;justify-content:center;margin-top:22px}
#xmas .xa a,#xmas .xa button{font:inherit;font-size:.92rem;font-weight:600;padding:11px 20px;border-radius:2px;cursor:pointer;text-decoration:none}
#xmas .xgo{background:linear-gradient(180deg,#E3C688,#C29A50);color:#10261E;border:0}
#xmas .xgo:hover{filter:brightness(1.07)}
#xmas .xno{background:transparent;color:#F4ECDB;border:1px solid rgba(244,236,219,.4)}
#xmas .xno:hover{border-color:#F4ECDB}
#xmas .xskip{margin-top:14px;background:none;border:0;font:inherit;font-size:.78rem;color:rgba(244,236,219,.55);text-decoration:underline;text-underline-offset:3px;cursor:pointer}
#xmas .xskip:hover{color:#F4ECDB}
#xmas .xx{position:absolute;top:22px;right:22px;width:34px;height:34px;border:0;border-radius:50%;background:transparent;color:rgba(244,236,219,.7);font-size:22px;line-height:1;cursor:pointer;z-index:2}
#xmas .xx:hover{color:#fff;background:rgba(255,255,255,.08)}
#xmas .xc:focus{outline:none}
#xmas :focus-visible{outline:2px solid #E6CB8E;outline-offset:3px}
@media (max-width:440px){#xmas .xen{font-size:2.15rem}}
@media (max-width:380px){#xmas .xi{padding:22px 16px 18px}#xmas .xen{font-size:1.95rem}#xmas .xa a,#xmas .xa button{padding:10px 15px}}
@media (max-height:780px){#xmas .xi{padding:16px 22px 14px}#xmas .xart{width:150px}#xmas .xen{font-size:2.1rem;margin-top:2px}#xmas .xv{margin-top:8px;line-height:1.6}#xmas .xd{margin:12px 10px 10px}#xmas .xdate{margin-top:4px;font-size:1.3rem}#xmas .xp{margin-top:6px}#xmas .xa{margin-top:14px}#xmas .xskip{margin-top:8px}#xmas .xx{top:18px;right:18px}}
@media (max-height:620px){#xmas .xv{display:none}}
#xmas{overflow:auto}
@media (prefers-reduced-motion:reduce){#xmas .xc,#xmas .xstar{animation:none}}
</style>
<div class="xc" tabindex="-1" autofocus><canvas aria-hidden="true"></canvas>
<button class="xx" type="button" data-x aria-label="닫기">&times;</button>
<div class="xf"><div class="xi">
<svg class="xart" viewBox="0 0 210 92" aria-hidden="true">
<defs><radialGradient id="xg" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#F6E2AE" stop-opacity=".55"/><stop offset="1" stop-color="#F6E2AE" stop-opacity="0"/></radialGradient>
<linearGradient id="xgold" x1="0" x2="1"><stop offset="0" stop-color="#B8893B"/><stop offset=".5" stop-color="#F1DDA6"/><stop offset="1" stop-color="#C29A50"/></linearGradient></defs>
<g class="xstar"><circle cx="105" cy="34" r="30" fill="url(#xg)"/>
<path d="M105 4v60M75 34h60M86 15l38 38M124 15l-38 38" stroke="#E9D19A" stroke-width=".6" opacity=".55"/>
<path d="M105 14l3.2 16.8L125 34l-16.8 3.2L105 54l-3.2-16.8L85 34l16.8-3.2Z" fill="url(#xgold)"/></g>
<path d="M2 86c30-10 52-12 74-6 12 3 22 3 29 0 20-8 52-10 103 6" fill="none" stroke="url(#xgold)" stroke-width="1"/>
<g fill="none" stroke="url(#xgold)" stroke-width="1" stroke-linejoin="round"><path d="M90 82V70l15-11 15 11v12"/><path d="M99 82v-7h12v7"/></g>
<g fill="url(#xgold)"><circle cx="40" cy="70" r="1"/><circle cx="168" cy="64" r="1.2"/><circle cx="26" cy="52" r=".8"/><circle cx="186" cy="46" r=".8"/><circle cx="150" cy="22" r=".9"/><circle cx="58" cy="18" r=".9"/></g>
</svg>
<p class="xen" lang="en">Merry Christmas</p>
<h2 id="xmas-title">기쁜 성탄을 축하합니다</h2>
<p class="xv">지극히 높은 곳에서는 하나님께 영광이요<br>땅에서는 하나님이 기뻐하신 사람들 중에 평화로다<cite>누가복음 2:14</cite></p>
<div class="xd" aria-hidden="true">✦</div>
<div class="xl">성탄절 예배</div>
<div class="xdate">12월 25일 금요일</div>
<div class="xtime">오전 11시</div>
<p class="xp">우간다 한인교회 · 캄팔라 루보와<br>가족과 이웃을 초대해 함께 오세요</p>
<div class="xa"><a class="xgo" href="visit.html">오시는 길</a><button class="xno" type="button" data-x>닫기</button></div>
<button class="xskip" type="button" data-skip>오늘 하루 보지 않기</button>
</div></div></div>
</dialog>
<script>
(function(){
 if(new Date()>=new Date('2026-12-25T21:00:00Z'))return; /* 캄팔라 시간 12월 26일 0시에 자동 종료 */
 var K='ukc-xmas-skip',today=new Date().toISOString().slice(0,10);
 try{if(localStorage.getItem(K)===today)return}catch(e){}
 var d=document.getElementById('xmas');if(!d||typeof d.showModal!=='function')return;
 var raf,run=false;
 function close(){run=false;cancelAnimationFrame(raf);d.close()}
 d.querySelectorAll('[data-x]').forEach(function(b){b.addEventListener('click',close)});
 d.querySelector('[data-skip]').addEventListener('click',function(){try{localStorage.setItem(K,today)}catch(e){}close()});
 d.addEventListener('click',function(e){if(e.target===d)close()});
 d.addEventListener('cancel',function(){run=false});
 d.showModal();
 if(matchMedia('(prefers-reduced-motion: reduce)').matches)return;
 var c=d.querySelector('canvas'),x=c.getContext('2d'),w,h,r=window.devicePixelRatio||1,f=[];
 function size(){w=c.offsetWidth;h=c.offsetHeight;c.width=w*r;c.height=h*r;x.setTransform(r,0,0,r,0,0)}
 size();for(var i=0;i<38;i++)f.push({x:Math.random()*w,y:Math.random()*h,s:.6+Math.random()*1.6,v:.15+Math.random()*.35,p:Math.random()*6});
 run=true;(function tick(){if(!run)return;x.clearRect(0,0,w,h);
  for(var i=0;i<f.length;i++){var o=f[i];o.y+=o.v;o.p+=.01;o.x+=Math.sin(o.p)*.15;if(o.y>h+4){o.y=-4;o.x=Math.random()*w}
   x.globalAlpha=.25+o.s*.2;x.fillStyle='#F6EEDC';x.beginPath();x.arc(o.x,o.y,o.s,0,6.283);x.fill()}
  raf=requestAnimationFrame(tick)})();
})();
</script>
'''

# 옛 글 위에 붙이는 최신 정보 (글 번호 -> HTML)
POST_UPDATES = {
 "140187726533": """<section class="update">
<h2>2026년 12월 기준 차량 렌트 정보</h2>
<p>대부분의 렌트 회사가 차량과 기사 비용만 받고 <b>기름값은 따로</b> 받습니다.</p>
<div class="table-scroll"><table class="table"><thead><tr><th>차량</th><th>하루 요금 (기사 포함, 기름값 별도)</th></tr></thead><tbody>
<tr><td>14인승 승합차 (도요타 하이에이스, 현지에서 &lsquo;드론&rsquo;)</td><td>약 35만 실링 (80달러 안팎)</td></tr>
<tr><td>사파리 밴 (지붕 열리는 승합차)</td><td>약 90~120달러</td></tr>
<tr><td>코스터 버스 (25~30인승)</td><td>약 130~150달러부터</td></tr>
<tr><td>대형 버스 (50~60인승)</td><td>약 350달러</td></tr>
</tbody></table></div>
<p>기사를 따로 구하면 하루 30~50달러 정도이며, 보통 기사의 식비와 숙박이 포함됩니다. 지방 장거리 일정은 시내 운행보다 비쌉니다.</p>
<h3>기름값</h3>
<p>2026년 초 리터당 5천 실링 안팎이던 기름값이, 7월 유류세 인상(리터당 200실링)과 실링 약세로 계속 올라 12월 캄팔라에서는 휘발유 7천 실링, 경유 7천5백 실링 가까이 됩니다. 지방은 조금 더 비쌉니다. 승합차와 버스는 대부분 경유차라 예산을 넉넉히 잡으세요.</p>
<h3>마타투 (합승 승합차)</h3>
<p>14인승 합승 승합차는 캄팔라 시내 한 번 타는 데 2천~4천 실링 정도였지만, 11월 기름값 상승으로 버스·합승 요금이 올랐고 12월에 더 오를 수 있습니다.</p>
<p class="note">렌트 요금은 여러 렌트 회사가 2026년에 공개한 요금을 모은 참고 범위입니다. 계약 전에 기름값 포함 여부, 기사 숙박·식비, 보험, 차량 상태를 꼭 확인하고, 교회를 통해 믿을 만한 업체를 소개받는 것을 권합니다.</p>
<p class="update-src">출처: Daily Monitor(2026년 12월 기름값 보도), AllAfrica(2026년 11월 버스 요금), TourHQ·Uganda Car Hire 등 렌트 업체의 2026년 요금 안내</p>
</section>""",
}

EMPTY = {p["logNo"] for p in POSTS if not p["images"] and len(p["text"].strip(" .")) < 5}

def esc(s): return html.escape(s or "", quote=True)

def ymd(d):
    y, m, dd = [int(x) for x in re.findall(r"\d+", d)[:3]]
    return date(y, m, dd)

for p in POSTS:
    p["d"] = ymd(p["date"])
POSTS.sort(key=lambda p: (p["d"], p["logNo"]), reverse=True)
BY = {p["logNo"]: p for p in POSTS}

NAV = [("about.html", "교회 소개", [("about.html#greeting", "담임목사 인사말"), ("about.html#vision", "교회 표어"), ("about.html#history", "교회 연혁"), ("about.html#facility", "교회 시설"), ("about.html#groups", "부서와 모임")]),
       ("worship.html", "예배 안내", [("worship.html", "예배와 모임 시간"), ("worship.html#annual", "연간 일정"), ("worship.html#feasts", "절기 예배 기록")]),
       ("mission.html", "선교 사역", [("mission.html#medical", "의료 선교"), ("mission.html#water", "물 사역"), ("mission.html#island", "섬 선교"), ("mission.html#share", "이웃 나눔")]),
       ("news.html", "교회 소식", [("news.html", "전체 소식"), ("gallery.html", "사진첩")]),
       ("life.html", "우간다 생활정보", [("life.html#safety", "안전과 여행경보"), ("life.html#visa", "비자와 입국"), ("life.html#health", "건강과 예방접종"), ("life.html#school", "자녀 교육"), ("life.html#embassy", "대사관 연락처")]),
       ("visit.html", "오시는 길", [])]

MARK = ('<svg class="brand-mark" viewBox="0 0 40 40" aria-hidden="true">'
        '<path d="M4 20 L20 7 L36 20" fill="none" stroke="#C98A2B" stroke-width="4" stroke-linejoin="round"/>'
        '<rect x="18" y="1" width="4" height="10" fill="#23412F"/><rect x="15" y="3.5" width="10" height="3.5" fill="#23412F"/>'
        '<path d="M8 22 v14 h24 v-14" fill="none" stroke="#23412F" stroke-width="3"/>'
        '<path d="M8 31 q6 -4 12 0 t12 0" fill="none" stroke="#7A9A5B" stroke-width="2.5"/></svg>')

def page(title, body, current="", depth=0, desc=""):
    up = "../" * depth
    items = []
    for h, t, sub in NAV:
        cur = " aria-current=page" if h == current or (current == "gallery.html" and h == "news.html") else ""
        subm = ("<ul class=sub>" + "".join(f'<li><a href="{up}{sh}">{st}</a></li>' for sh, st in sub) + "</ul>") if sub else ""
        items.append(f'<li><a class=top href="{up}{h}"{cur}>{t}</a>{subm}</li>')
    nav = "<ul class=menu>" + "".join(items) + "</ul>"
    full = f"{title} | {CHURCH['name']}" if title != CHURCH["name"] else f"{CHURCH['name']} {CHURCH['en']}"
    desc = desc or "우간다 캄팔라에 있는 한인교회입니다. 2000년 설립, 매주일 오전 11시 예배."
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(full)}</title>
<meta name="description" content="{esc(desc)}">
<meta property="og:title" content="{esc(full)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="https://ugandakc.all.ug/{PHOTO}church_exterior.jpg">
<link rel="icon" type="image/png" href="{up}assets/favicon.png">
<link rel="apple-touch-icon" href="{up}assets/apple-touch-icon.png">
<link rel="preconnect" href="https://cdn.jsdelivr.net">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Serif+KR:wght@400;500;600&display=swap">
<link rel="stylesheet" href="{up}assets/css/style.css?v={CSSV}">
</head>
<body>
<a class="skip" href="#main">본문 바로가기</a>
<div class="util"><div class="wrap"><span>주일예배 오전 11시 · 우간다 캄팔라 루보와</span><span><a href="tel:{CHURCH['phone'].replace('-', '')}">{CHURCH['phone']}</a><a href="{BLOG}">네이버 블로그</a></span></div></div>
<header class="site-head"><div class="wrap">
<a class="brand" href="{up}index.html"><img class="brand-logo" src="{up}assets/logo.png" alt="UKC 우간다 한인교회 로고" width="46" height="46"><span class="brand-name">{CHURCH['name']}<small>{CHURCH['en']} · Kampala</small></span></a>
<button class="nav-toggle" type="button" aria-expanded="false" aria-controls="nav">메뉴</button>
<nav class="nav" id="nav" aria-label="주 메뉴">{nav}</nav>
</div></header>
<main id="main">
{body}
</main>
<nav class="related" aria-label="관련 사이트"><div class="wrap">
<a href="{BLOG}">우간다 한인교회 네이버 블로그</a><a href="{up}life.html#embassy">주우간다 대한민국 대사관</a><a href="{up}posts/140187289066.html">우간다 한글학교</a><a href="{up}posts/140187289069.html">국제학교 안내</a><a href="{up}life.html#visa">비자·입국 안내</a>
</div></nav>
<footer class="site-foot">
<div class="wrap foot-main">
<div><strong>{CHURCH['name']}</strong><p>{CHURCH['area']} · {CHURCH['pobox']}</p><p>대표전화 <a href="tel:{CHURCH['phone'].replace('-', '')}">{CHURCH['phone']}</a> · 담임목사 {CHURCH['pastor']}</p></div>
<div class="foot-links"><a href="{up}worship.html">예배 안내</a><a href="{up}visit.html">오시는 길</a><a href="{up}gallery.html">사진첩</a></div>
</div>
<div class="foot-bottom"><div class="wrap"><span>© {CHURCH['en']}</span><span>2013–2018 네이버 블로그 글을 옮겨 왔습니다.</span></div></div>
</footer>
<script src="{up}assets/js/site.js?v={JSV}"></script>
</body>
</html>
"""

def img(fn, alt, cls="", depth=0, lazy=True):
    up = "../" * depth
    return (f'<img src="{up}{PHOTO}{fn}" alt="{esc(alt)}" data-photo{" class=" + chr(34) + cls + chr(34) if cls else ""}'
            f'{" loading=lazy" if lazy else ""} decoding="async">')

def post_url(p, depth=0):
    return ("../" * depth) + f"posts/{p['logNo']}.html"

def thumb(p):
    return p["images"][0] if p["images"] else None

def post_list(items, depth=0, data=True):
    out = ['<ul class="post-list">']
    for p in items:
        th = thumb(p)
        timg = img(th, "", depth=depth) if th else '<span></span>'
        attrs = f' data-year="{p["d"].year}" data-cat="{CAT.get(p["cat"], "")}"' if data else ""
        out.append(f'<li{attrs}><a href="{post_url(p, depth)}"><time datetime="{p["d"].isoformat()}">'
                   f'{p["d"].year}.{p["d"].month:02d}.{p["d"].day:02d}</time>'
                   f'<span><span class="t">{esc(p["title"].strip())}</span><br><span class="c">{CAT.get(p["cat"], "")} · 사진 {len(p["images"])}장</span></span>'
                   f'{timg}</a></li>')
    out.append("</ul>")
    return "\n".join(out)

END = tuple(".!?~^…)\"'”’다요죠네:]>") 

def rejoin(t):
    # 블로그 편집기가 문장 중간에 넣은 줄바꿈을 이어 붙임
    lines = t.split("\n"); out = []
    for ln in lines:
        s = ln.strip()
        if out and s and not s.startswith("|"):
            j = len(out) - 1
            while j >= 0 and not out[j].strip(): j -= 1
            prev = out[j].strip() if j >= 0 else ""
            if prev and not prev.startswith("|") and not prev.endswith(END) and not prev.startswith(("▲", "-", "*")) and len(prev) > 12:
                del out[j + 1:]
                out[j] = prev + " " + s
                continue
        out.append(ln)
    return "\n".join(out)

def text_html(t, raw=False):
    t = t if raw else rejoin(t)
    # 블로그의 표(| a | b |)는 표로, 나머지는 문단으로
    parts, buf, rows = [], [], []
    def flush_p():
        if buf:
            parts.append("<p>" + esc("\n".join(buf)).strip() + "</p>"); buf.clear()
    def flush_t():
        if rows:
            body = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in rows if any(r))
            if body: parts.append(f'<div class="table-scroll"><table class="table">{body}</table></div>')
            rows.clear()
    for line in t.split("\n"):
        if line.startswith("|") and line.endswith("|"):
            flush_p()
            cells = [c.strip() for c in line.strip("|").split("|")]
            rows.append([c for c in cells if c])
        elif not line.strip():
            flush_t(); flush_p()
        else:
            flush_t(); buf.append(line)
    flush_t(); flush_p()
    return "\n".join(parts)

def write(rel, content):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(content)

# ---------- 글 페이지 ----------
def build_posts():
    seq = [p for p in POSTS if p["logNo"] not in EMPTY]
    for i, p in enumerate(POSTS):
        body = []
        for b in p.get("blocks", []):
            if "img" in b:
                body.append(f'<figure>{img(b["img"], p["title"].strip() + " 사진", depth=1)}</figure>')
            else:
                body.append(text_html(b["text"], p.get("updated")))
        if not body:
            if p["logNo"] not in POST_UPDATES: body.append("<p>원래 블로그에도 본문이 비어 있던 글입니다.</p>")
        if p.get("videos"):
            body.append('<p>원래 글에 동영상이 있습니다. 아래 원문 링크에서 볼 수 있습니다.</p>')
        nav = ""
        if p in seq:
            j = seq.index(p)
            newer = seq[j - 1] if j > 0 else None
            older = seq[j + 1] if j + 1 < len(seq) else None
            nav = '<div class="pager">' + (f'<a href="{older["logNo"]}.html">이전 글: {esc(older["title"].strip())}</a>' if older else "<span></span>") + \
                  (f'<a href="{newer["logNo"]}.html">다음 글: {esc(newer["title"].strip())}</a>' if newer else "<span></span>") + "</div>"
        section = {"13": ("mission.html", "선교 사역"), "16": ("life.html", "우간다 생활정보"), "17": ("life.html", "우간다 생활정보"),
                   "18": ("life.html", "우간다 생활정보"), "19": ("life.html", "우간다 생활정보")}.get(p["cat"], ("news.html", "교회 소식"))
        oldnote = '<p class="note">2013년에 쓴 글이라 지금과 다를 수 있습니다. <a href="../life.html">최신 우간다 생활정보</a>를 함께 확인하세요.</p>' if p["cat"] in ("16", "17", "18", "19") and p["logNo"] not in POST_UPDATES and not p.get("updated") else ""
        first_text = next((b["text"] for b in p.get("blocks", []) if "text" in b), "")
        html_ = f"""<article class="article">
<div class="crumb"><a href="../{section[0]}">{section[1]}</a></div>
<h1>{esc(p['title'].strip())}</h1>
<div class="meta"><time datetime="{p['d'].isoformat()}">{p['d'].year}년 {p['d'].month}월 {p['d'].day}일</time><span>{CAT.get(p['cat'], '')}</span><span>사진 {len(p['images'])}장</span></div>
{POST_UPDATES.get(p["logNo"], "")}
<div class="body">
{chr(10).join(body)}
</div>
{oldnote}{'' if p.get('source') == 'drive' or p.get('updated') else f'<p class="source">네이버 블로그에서 옮겨 온 글입니다. <a href="{p["url"]}">원문 보기</a></p>'}
{nav}
</article>"""
        write(f"posts/{p['logNo']}.html", page(p["title"].strip(), html_, section[0], depth=1,
                                               desc=re.sub(r"\s+", " ", first_text)[:140]))

# ---------- 홈 ----------
ICONS = {  # 24px 선 아이콘
    "church": '<path d="M12 2v4M10 4h4M5 11l7-5 7 5M6 10v11h12V10M10 21v-5h4v5"/>',
    "person": '<circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "calendar": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    "hands": '<path d="M12 21s-7-4.5-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 11c0 5.5-7 10-7 10z"/>',
    "news": '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 8h8M8 12h8M8 16h5"/>',
    "photo": '<rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="10" r="2"/><path d="M21 16l-5-5-8 8"/>',
    "pin": '<path d="M12 21s-6-5.5-6-11a6 6 0 0 1 12 0c0 5.5-6 11-6 11z"/><circle cx="12" cy="10" r="2.2"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.5 3 14.5 0 18M12 3c-3 3.5-3 14.5 0 18"/>',
}
def icon(k):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true">{ICONS[k]}</svg>'

QUICK = [("about.html", "교회 소개", "church"), ("about.html#greeting", "담임목사 인사", "person"),
         ("worship.html", "예배 안내", "clock"), ("worship.html#annual", "연간 일정", "calendar"),
         ("mission.html", "선교 사역", "hands"), ("news.html", "교회 소식", "news"),
         ("gallery.html", "사진첩", "photo"), ("life.html", "우간다 생활정보", "globe"), ("visit.html", "오시는 길", "pin")]

SLIDES = [("church_exterior.jpg", "은혜의 샘이 넘치는<br>아름다운 교회", "2000년부터 캄팔라에서 한인 가정과 선교사님, 이 땅의 이웃이 함께 예배합니다.", "about.html", "교회 소개 보기"),
          ("140187288995_09.jpg", "빅토리아 호수 너머<br>섬마을로 갑니다", "부칼리 섬과 부카야 섬에 진료소를 세우고 의료 선교를 이어 왔습니다.", "mission.html", "선교 사역 보기"),
          ("221115946686_01.jpg", "사랑과 기쁨을 주는<br>행복한 교회", "해마다 우간다의 한인 선교사님들을 초청해 함께 예배하고 교제합니다.", "news.html", "교회 소식 보기")]

def board(title, href, items):
    li = "".join(f'<li><a href="{post_url(p)}"><span>{esc(p["title"].strip())}</span><time>{p["d"].year}.{p["d"].month:02d}.{p["d"].day:02d}</time></a></li>' for p in items)
    return f'<section class="board"><h3><a href="{href}">{title}<span class="plus" aria-hidden="true">+</span><span class="sr">더 보기</span></a></h3><ul>{li}</ul></section>'

def build_home():
    ok = lambda p: p["logNo"] not in EMPTY
    times = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in WORSHIP)
    slides = "".join(f'''<div class="slide{" is-on" if i == 0 else ""}" data-slide aria-roledescription="slide" aria-label="{i+1} / {len(SLIDES)}"{"" if i == 0 else " aria-hidden=true"}>
{img(fn, "", "hero-img", lazy=(i > 0))}
<div class="wrap"><span class="since">Since 2000 · Kampala, Uganda</span><h2 class="hero-title">{h}</h2><p>{t}</p><a class="hero-btn" href="{href}"{"" if i == 0 else " tabindex=-1"}>{bt}</a></div></div>''' for i, (fn, h, t, href, bt) in enumerate(SLIDES))
    dots = "".join(f'<button type="button" data-go="{i}" aria-label="{i+1}번째 화면"{" aria-current=true" if i == 0 else ""}></button>' for i in range(len(SLIDES)))
    quick = "".join(f'<a href="{h}">{icon(k)}<span>{t}</span></a>' for h, t, k in QUICK)
    tiles = "".join(f'<a class="mission" href="mission.html#{k}">{img(fn, t)}<h3>{t}</h3><p>{d}</p></a>' for k, t, d, fn in MISSIONS)
    boards = (board("교회 소식", "news.html", [p for p in POSTS if p["cat"] in ("12", "21") and ok(p)][:5]) +
              board("선교 소식", "mission.html", [p for p in POSTS if p["cat"] == "13" and ok(p)][:5]) +
              board("우간다 생활", "life.html#archive", [p for p in POSTS if p["cat"] in ("16", "18", "19") and ok(p)][:5]) +
              board("단기선교 안내", "life.html#archive", [p for p in POSTS if p["cat"] == "17" and ok(p)][:5]))
    gal = [p for p in POSTS if p["cat"] == "12" and len(p["images"]) >= 5][:8]
    gallery = "".join(f'<a class="album" href="{post_url(p)}">{img(p["images"][0], "")}<span>{esc(p["title"].strip())}</span></a>' for p in gal)
    body = f"""<h1 class="sr">{CHURCH['name']}</h1>
{POPUP}
<section class="hero" aria-roledescription="carousel" aria-label="교회 소개 화면">
{slides}
<div class="hero-ctrl wrap"><div class="dots">{dots}</div><button type="button" class="pause" aria-label="자동 넘김 멈추기">멈춤</button></div>
</section>
<section class="times" aria-labelledby="t-h"><div class="wrap"><div class="times-card">
<div><h2 id="t-h">예배 시간</h2><p>처음 오셔도 편하게 오세요.<br><a href="worship.html">예배 안내 자세히</a></p></div>
<dl class="time-list">{times}</dl>
</div></div></section>
<nav class="quick wrap" aria-label="바로가기">{quick}</nav>
<section class="section tint boards-wrap"><div class="wrap boards">{boards}</div></section>
<section class="section"><div class="wrap greet">
<figure>{img("140186807194_01.jpg", "오성욱 담임목사")}</figure>
<div><span class="qmark" aria-hidden="true">“</span><blockquote>땅 끝에서 주님의 이름으로 문안드립니다. 우간다 한인교회가 이곳 한인 사회와 현지인들에게 참된 하나님의 사랑과 기쁨이 되기를 소망합니다.</blockquote>
<p class="sign">담임목사 오성욱 · <a href="about.html#greeting">인사말 전문 읽기</a></p></div>
</div></section>
<section class="section tint"><div class="wrap">
<div class="section-head"><div><h2>선교 사역</h2><p>교회 밖으로 나가 물과 약과 말씀을 나눕니다.</p></div><a class="more" href="mission.html">사역 전체 보기</a></div>
<div class="mission-grid">{tiles}</div>
</div></section>
<section class="section"><div class="wrap">
<div class="section-head"><div><h2>사진첩</h2></div><a class="more" href="gallery.html">사진첩 전체 보기</a></div>
<div class="albums">{gallery}</div>
</div></section>"""
    write("index.html", page(CHURCH["name"], body, ""))

# ---------- 사진첩 ----------
def build_gallery():
    items = [p for p in POSTS if len(p["images"]) >= 2]
    years = sorted({p["d"].year for p in items}, reverse=True)
    btn = '<button type="button" data-filter="all" aria-pressed="true">전체</button>' + \
          "".join(f'<button type="button" data-filter="{y}" aria-pressed="false">{y}</button>' for y in years)
    al = "".join(f'<a class="album" data-year="{p["d"].year}" href="{post_url(p)}">{img(p["images"][0], "")}<span>{esc(p["title"].strip())}</span><small>{p["d"].year}.{p["d"].month:02d}.{p["d"].day:02d} · {len(p["images"])}장</small></a>' for p in items)
    total = sum(len(p["images"]) for p in POSTS)
    body = f"""<div class="page-head"><div class="wrap"><h1 class="page-title">사진첩</h1><p>앨범 {len(items)}개, 사진 {total}장입니다.</p></div></div>
<section class="section"><div class="wrap"><div class="filters" role="group" aria-label="연도별로 보기">{btn}</div><div class="albums">{al}</div></div></section>"""
    write("gallery.html", page("사진첩", body, "gallery.html"))

# ---------- 교회 소개 ----------
def build_about():
    greet = BY["140186807194"]["text"]
    hist = "".join(f'<li class="{"key" if k else ""}"><time>{d}</time><div><span>{esc(t)}</span>{f"<small>{esc(n)}</small>" if n else ""}</div></li>' for d, t, n, k in HISTORY)
    fac = BY["140187411680"]
    fac_figs = "".join(f'<figure>{img(b["img"], "교회 시설 사진")}</figure>' if "img" in b else f'<p>{esc(b["text"])}</p>' for b in fac["blocks"])
    body = f"""<div class="page-head"><div class="wrap"><h1 class="page-title">교회 소개</h1><p>우간다 한인교회는 2000년 1월 캄팔라에서 설립되었습니다.</p></div></div>
<div class="wrap">
<section class="two" id="greeting"><h2>담임목사 인사말</h2><div class="prose">
<figure style="margin:0 0 24px;max-width:360px">{img("140186807194_01.jpg", "오성욱 담임목사")}</figure>
{text_html(greet)}</div></section>
<section class="two" id="vision"><h2>교회 표어</h2><div class="prose">
{''.join(f'<p style="font-family:var(--serif);font-size:24px;margin:0 0 8px">{m}</p>' for m in CHURCH['motto'])}
<p style="margin-top:20px">이 교회를 통해 많은 한인과 현지인들이 하나님을 만나고, 주 안에서 한 형제·자매가 되어 이 땅을 향한 하나님의 꿈을 함께 펼쳐 가기를 소망합니다.</p>
<figure style="margin:24px 0 0">{img("140186808744_02.jpg", "우간다 한인교회")}</figure>
</div></section>
<section class="two" id="history"><h2>교회 연혁</h2><ol class="timeline">{hist}</ol></section>
<section class="two" id="facility"><h2>교회 시설</h2><div class="prose article" style="padding:0;margin:0">{fac_figs}</div></section>
<section class="two" id="past"><h2>지난 사진</h2><div class="prose article" style="padding:0;margin:0">
{''.join(f'<figure>{img(b["img"], "지난 교회 사진")}</figure>' if "img" in b else f'<p>{esc(b["text"])}</p>' for b in BY["140187288990"]["blocks"])}
</div></section>
<section class="two" id="groups"><h2>부서와 모임</h2><div class="prose">
<h3>찬양대</h3><p>주일 예배 찬양을 맡습니다. 찬양팀은 주일 오후 2시에 연습합니다. <a href="posts/140187353695.html">찬양대 사진</a></p>
<h3>주일학교</h3><p>유·초등부는 주일 오전 11시에 예배하고, 해마다 여름성경학교를 엽니다. <a href="posts/140195977817.html">2013 여름성경학교</a></p>
<h3>중·고등부</h3><p>방학이면 케냐와 우간다 곳곳에서 공부하던 아이들이 모여 연합 수련회를 엽니다. <a href="posts/140193151546.html">수련회 이야기</a></p>
<h3>청년부</h3><p>토요일 성경 모임과 주일 예배 후 모임이 있습니다. <a href="posts/221040300843.html">청년부 모임</a></p>
<h3>여전도회·남전도회</h3><p>성탄 나눔과 바자회를 맡아 이웃을 섬깁니다. <a href="posts/221164798546.html">크리스마스 나눔</a></p>
<h3>미용 봉사</h3><p>한국인 머리 손질이 쉽지 않은 우간다에서 사모님이 성도와 선교사님의 머리를 잘라 드립니다.</p>
</div></section>
</div>"""
    write("about.html", page("교회 소개", body, "about.html"))

# ---------- 예배 안내 ----------
def build_worship():
    rows = "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in WORSHIP)
    ann = "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in ANNUAL)
    body = f"""<div class="page-head"><div class="wrap"><h1 class="page-title">예배 안내</h1><p>담임목사 {CHURCH['pastor']} · 문의 {CHURCH['phone_local']}</p></div></div>
<div class="wrap">
<section class="two"><h2>예배와 모임</h2><div class="table-scroll"><table class="table"><thead><tr><th>예배</th><th>시간</th></tr></thead><tbody>{rows}</tbody></table>
<p class="note">2018년 예배안내 기준입니다. 방문 전에 교회로 한 번 확인해 주세요.</p></div></section>
<section class="two" id="annual"><h2>연간 일정</h2><div class="table-scroll"><table class="table"><thead><tr><th>월</th><th>예배와 행사</th></tr></thead><tbody>{ann}</tbody></table>
<p class="note">매월 첫째 주일에는 구역 또는 부서별 헌신예배를 드립니다. 2018 연간계획표를 바탕으로 정리했습니다.</p></div></section>
<section class="two" id="feasts"><h2>절기 예배 기록</h2>{post_list([p for p in POSTS if re.search("부활|추수|성탄|크리스마스|신년|세족", p["title"]) and p["cat"] == "12"], data=False)}</section>
</div>"""
    write("worship.html", page("예배 안내", body, "worship.html"))

# ---------- 선교 ----------
def build_mission():
    m = [p for p in POSTS if p["cat"] == "13" and p["logNo"] not in EMPTY]
    groups = {"medical": [], "water": [], "share": [], "island": []}
    for p in m:
        g = mission_group(p)
        groups[g].append(p)
        if re.search("부칼리|부카야", p["title"]): groups["island"].append(p)
    groups["medical"] = [p for p in groups["medical"] if p not in groups["island"]] or groups["medical"]
    secs = []
    for k, t, d, fn in MISSIONS:
        secs.append(f'<section class="two" id="{k}"><h2>{t}</h2><div><p style="margin-top:0;max-width:40em">{d}</p>{post_list(groups[k], data=False)}</div></section>')
    body = f"""<div class="page-head"><div class="wrap"><h1 class="page-title">선교 사역</h1><p>한인 선교사님들, 베데스다 병원, 후원 교회와 함께 우간다 곳곳을 찾아갑니다.</p></div></div>
<div class="wrap">{''.join(secs)}
<section class="two" id="partners"><h2>함께한 교회와 기관</h2><div class="prose">
<p>UBF 베데스다 병원(임현석 선교사), 물라고 국립병원 현지 의사들, 마케레레 의과대학생, 대구 은천교회, 창원왕성교회 단기선교팀, 뉴욕 뉴하트 미션교회, 안산동산교회(Good Partners), KEMAN 선교회와 함께 사역했습니다.</p>
<p>단기선교를 준비하신다면 <a href="life.html">우간다 생활정보</a>에서 비자·여행경보·예방접종을 먼저 확인해 주세요.</p></div></section>
</div>"""
    write("mission.html", page("선교 사역", body, "mission.html"))

# ---------- 소식 ----------
def build_news():
    items = [p for p in POSTS if p["cat"] in ("12", "21") and p["logNo"] not in EMPTY]
    years = sorted({p["d"].year for p in items}, reverse=True)
    btn = '<button type="button" data-filter="all" aria-pressed="true">전체</button>' + \
          "".join(f'<button type="button" data-filter="{y}" aria-pressed="false">{y}</button>' for y in years)
    body = f"""<div class="page-head"><div class="wrap"><h1 class="page-title">교회 소식</h1><p>예배, 행사, 부서 모임 이야기 {len(items)}편입니다.</p></div></div>
<section class="section"><div class="wrap"><div class="filters" role="group" aria-label="연도별로 보기">{btn}</div>{post_list(items)}</div></section>"""
    write("news.html", page("교회 소식", body, "news.html"))

# ---------- 생활정보 ----------
LIFE_UPDATED = "2026년 12월 20일"

# 2026년 12월 기준으로 새로 확인한 생활정보. 바뀌면 이 목록만 고치면 됩니다.
LIFE_GUIDE = [
 ("safety", "안전과 여행경보", [
   ("한국 외교부", "우간다 전 지역에 <b>특별여행주의보</b>가 내려져 있습니다. 2026년 5월 에볼라 확산으로 기존 2단계(여행자제)에서 올렸고, 12월 초에도 연장됐습니다. 방문 전 해외안전여행 누리집(0404.go.kr)에서 최신 단계를 꼭 확인하세요."),
   ("에볼라", "2026년 5월 콩고민주공화국에서 번진 분디부교형 에볼라로 우간다에서도 20명이 확진됐지만, 8월 말 세계보건기구가 우간다 내 유행 종료를 선언했습니다. 이웃 콩고민주공화국에서는 아직 유행이 이어지고 있어 서부 국경 지역은 특히 주의가 필요합니다."),
   ("치안", "캄팔라 등 큰 도시에서 강도·주거침입 같은 범죄가 일어나고, 테러 위협도 있습니다. 밤길 이동과 귀중품 노출을 피하고, 사람이 많이 모이는 곳에서는 주변을 살펴 주세요."),
 ]),
 ("visa", "비자와 입국", [
   ("전자비자 필수", "한국 국적자는 출발 전 우간다 이민청 전자비자 누리집(visas.immigration.go.ug)에서 미리 신청해야 합니다. 2026년 3월 발표된 무비자 40개국 명단에 한국은 없습니다."),
   ("요금과 기간", "단수 관광비자는 50달러(은행 수수료 별도)이고 최대 3개월 체류할 수 있습니다. 승인 후 90일 안에 입국하지 않으면 취소되어 다시 신청해야 합니다."),
   ("준비 서류", "6개월 이상 남은 여권 사본, 여권 사진, 여행 일정, 숙소 예약(또는 머물 주소) 등을 영어로 올립니다. 승인되면 입국할 때 지문과 사진을 등록합니다."),
   ("장기 체류", "선교사·직장인·학생은 목적에 맞는 체류 허가가 따로 필요합니다. 소속 단체나 학교와 먼저 상의하세요."),
 ]),
 ("health", "건강과 예방접종", [
   ("황열", "2026년 10월 이민청 공지로 황열 예방접종 증명서는 더 이상 입국 필수 서류가 아닙니다. 다만 우간다 전역에 황열 위험이 있어 접종은 여전히 권장되고, 다른 아프리카 나라로 이동할 때 요구될 수 있으니 접종 증명서를 챙기는 것이 좋습니다."),
   ("말라리아", "우간다 전역이 말라리아 위험 지역입니다. 단기 방문자는 출국 전 여행의학 진료에서 예방약을 처방받고, 모기장과 기피제를 쓰세요. 귀국 후 열이 나면 의사에게 아프리카에 다녀왔다고 꼭 말하고 말라리아 검사를 받으세요."),
   ("그 밖의 접종", "A형·B형 간염, 장티푸스, 파상풍 등은 출국 최소 한두 달 전에 여행의학 진료에서 상담받는 것이 좋습니다."),
 ]),
 ("money", "돈과 환율", [
   ("화폐", "우간다 실링(UGX)을 씁니다. 2026년 12월 평균 환율은 1달러에 약 4,300실링입니다(12월 초 4,300실링, 중순 4,330실링 안팎). 올해 실링 가치가 크게 떨어져 환율이 자주 바뀌니, 환전 직전에 다시 확인하세요."),
   ("달러 환전", "고액권(100달러)이 환율을 더 잘 받습니다. 오래되거나 찢어진 지폐는 받지 않는 곳이 많으니 깨끗한 최근 발행 지폐를 가져오세요."),
   ("모바일 머니", "현지에서는 MTN 모바일머니(MoMo)와 에어텔 머니를 가게·택시 결제에 널리 씁니다."),
 ]),
 ("flight", "항공편과 교통", [
   ("한국에서 가는 길", "인천에서 엔테베(EBB) 직항은 없고, 한 번 갈아타는 노선이 일반적입니다. 에티오피아항공(아디스아바바 경유, 17시간 안팎), 에미레이트(두바이), 카타르항공(도하), 터키항공(이스탄불), 에티하드(아부다비) 등이 운항합니다."),
   ("차량 렌트", '단기선교팀은 보통 기사가 딸린 14인승 승합차나 코스터 버스를 빌립니다. 2026년 기준 하루 100~150달러 안팎(기름값 별도)이고, 12월 캄팔라 기름값은 리터당 7천 실링을 넘었습니다. <a href="posts/140187726533.html">차량 렌트 자세히</a>'),
   ("공항", "엔테베 국제공항에서 캄팔라 시내까지는 보통 40분~1시간 걸립니다. 교회가 있는 루보와는 엔테베 도로 쪽이라 공항에서 비교적 가깝습니다."),
 ]),
 ("living", "생활 기반", [
   ("전기", "2025년 3월 말 민간 회사 우메메(Umeme)의 20년 운영권이 끝나고, 국영 우간다전력배전공사(UEDCL)가 전기 공급을 맡고 있습니다. 시내에서도 정전이 있을 수 있어 많은 가정이 발전기나 태양광·배터리를 함께 씁니다."),
   ("물", "캄팔라는 상수도가 대부분 들어오지만 수돗물은 끓이거나 정수해서 드세요. 지방은 지하수나 빗물, 급수차에 의존하는 곳이 많습니다."),
   ("장보기", "캄팔라에는 대형 쇼핑몰과 슈퍼마켓, 재래시장이 있어 생필품은 대부분 구할 수 있습니다. 한국 식재료는 일부 아시아 마트에서 구할 수 있지만 종류가 적습니다."),
 ]),
 ("school", "자녀 교육", [
   ("국제학교", "캄팔라에는 30곳 가까운 국제학교가 있습니다. 대표적인 곳은 우간다국제학교(ISU, IB 과정, 교회와 같은 루보와 지역), 캄팔라국제학교(KISU, 옛 카비라), 아가칸 학교, 레인보우 국제학교, 헤리티지 국제학교(기독교 학교) 등입니다. 학비와 입학 일정은 학교마다 달라 직접 문의해야 합니다."),
   ("한글학교", "우간다 한글학교는 토요일 오전 9시에 교회에서 모입니다. 자세한 내용은 교회로 문의해 주세요."),
 ]),
 ("travel", "여행과 국립공원", [
   ("입장료", "우간다야생동물청(UWA) 공식 요금표(2024–2026)에 따른 성인 1인 1일 입장료입니다. 퀸 엘리자베스 국립공원은 외국인 비거주자 40달러, 우간다 거주 외국인 30달러, 동아프리카 시민 2만 실링입니다. 머치슨 폭포 국립공원은 각각 45달러, 35달러, 2만5천 실링입니다. 입장권은 들어간 때부터 24시간 유효합니다. 2026년 12월 현재 UWA 홈페이지에는 이 요금표가 그대로 올라 있지만, 예고 없이 바뀔 수 있으니 출발 전 확인하세요."),
   ("고릴라 트래킹", "브윈디·음가힝가 고릴라 트래킹 허가는 UWA 공식 요금표 기준 외국인 비거주자 800달러, 거주 외국인 700달러이고, 2026년부터 4·5·11월 비수기에는 600달러입니다. 허가는 몇 달 전에 마감되는 경우가 많습니다."),
 ]),
 ("embassy", "주우간다 대한민국 대사관", [
   ("주소", "Plot 14, Ternan Road, Nakasero, Kampala (P.O.Box 27278)"),
   ("연락처", '전화 <a href="tel:+256414500197">+256-414-500-197/8</a> · 이메일 <a href="mailto:emb.kampala@mofa.go.kr">emb.kampala@mofa.go.kr</a>'),
   ("근무 시간", "월–목 07:45–16:00 (점심 12:30–13:30), 금 07:45–11:30. 사건·사고 같은 긴급 상황은 대사관 대표번호로 연락하세요."),
 ]),
]

LIFE_SOURCES = [
 ("외교부 해외안전여행", "https://www.0404.go.kr"),
 ("우간다 이민청 – 관광비자 안내", "https://www.immigration.go.ug/services/tourist-visa"),
 ("우간다 전자비자 신청", "https://visas.immigration.go.ug"),
 ("주우간다 대한민국 대사관 – 위치·연락처", "https://uga.mofa.go.kr/ug-en/wpge/m_10289/contents.do"),
 ("WHO 아프리카 – 우간다 에볼라 유행 종료", "https://www.afro.who.int/countries/uganda/news/uganda-ends-ebola-outbreak-following-completion-42-day-countdown"),
 ("미국 CDC – 에볼라 현황", "https://www.cdc.gov/ebola/situation-summary/index.html"),
 ("질병관리청 – 해외여행 감염병 정보", "https://kdca.go.kr/kdca/5488/subview.do"),
 ("우간다야생동물청(UWA)", "https://ugandawildlife.org"),
 ("Daily Monitor – 2026년 12월 기름값", "https://www.monitor.co.ug/uganda/business/markets/fuel-prices-defy-falling-crude-with-diesel-nearing-shs7-500-5665806"),
]

def build_life():
    toc = "".join(f'<a href="#{k}">{t}</a>' for k, t, _ in LIFE_GUIDE)
    secs = []
    for k, t, items in LIFE_GUIDE:
        dl = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in items)
        secs.append(f'<section class="two" id="{k}"><h2>{t}</h2><dl class="guide">{dl}</dl></section>')
    src = "".join(f'<li><a href="{u}">{n}</a></li>' for n, u in LIFE_SOURCES)
    old = [p for p in POSTS if p["cat"] in ("16", "17", "18", "19") and p["logNo"] not in EMPTY]
    body = f"""<div class="page-head"><div class="wrap"><h1 class="page-title">우간다 생활정보</h1><p>{LIFE_UPDATED} 기준으로 공식 자료를 확인해 정리했습니다.</p></div></div>
<div class="wrap">
<nav class="toc" aria-label="생활정보 목차">{toc}<a href="#archive">생활·단기선교 글</a></nav>
<p class="note">비자, 여행경보, 요금처럼 자주 바뀌는 내용이 많습니다. 출발 전에 아래 출처의 공식 안내를 꼭 다시 확인하세요.</p>
{''.join(secs)}
<section class="two" id="sources"><h2>출처</h2><ul class="sources">{src}</ul></section>
<section class="two" id="archive"><h2>생활·단기선교 글</h2><div><p style="margin-top:0">2026년 12월 기준으로 모두 새로 정리한 글입니다. 요금과 규정은 자주 바뀌니 출발 전 한 번 더 확인해 주세요.</p>{post_list(old, data=False)}</div></section>
</div>"""
    write("life.html", page("우간다 생활정보", body, "life.html", desc="우간다 비자, 여행경보, 건강, 환율, 항공편, 국제학교 정보를 2026년 12월 기준으로 정리했습니다."))

# ---------- 오시는 길 ----------
def build_visit():
    body = f"""<div class="page-head"><div class="wrap"><h1 class="page-title">오시는 길</h1><p>캄팔라 루보와(Lubowa) 지역에 있습니다.</p></div></div>
<section class="section"><div class="wrap visit-card">
<figure style="margin:0">{img("140186812083_01.jpg", "우간다 한인교회 약도")}</figure>
<dl>
<dt>교회</dt><dd>{CHURCH['name']} ({CHURCH['en']})</dd>
<dt>지역</dt><dd>{CHURCH['area']}</dd>
<dt>우편 주소</dt><dd>{CHURCH['pobox']}</dd>
<dt>전화</dt><dd><a href="tel:{CHURCH['phone'].replace('-', '')}">{CHURCH['phone']}</a></dd>
<dt>담임목사</dt><dd>{CHURCH['pastor']}</dd>
<dt>주일예배</dt><dd>주일 오전 11시</dd>
</dl>
</div>
<div class="wrap"><p class="note">주일에는 운동장을 주차장으로 씁니다. 처음 오시는 분은 전화로 길을 물어 주세요.</p></div></section>"""
    write("visit.html", page("오시는 길", body, "visit.html"))

def build_favicon():
    svg = MARK.replace(' class="brand-mark"', ' xmlns="http://www.w3.org/2000/svg"').replace(' aria-hidden="true"', "")
    write("assets/favicon.svg", svg)

if __name__ == "__main__":
    build_posts(); build_home(); build_gallery(); build_about(); build_worship(); build_mission(); build_news(); build_life(); build_visit(); build_favicon()
    print(f"글 {len(POSTS)}편, 페이지 생성 완료")
