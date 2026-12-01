#!/usr/bin/env python3
"""도시별 검색용 페이지(city/*.html)와 sitemap.xml을 만든다.
페이지는 열릴 때 clinics.json·travel.json을 다시 읽어 최신 가격으로 바꿔 그리므로,
이 스크립트는 도시 목록이 바뀔 때만 다시 돌리면 된다.  사용: python3 tools/build_seo.py
"""
import json, html, os, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://usingus1.github.io/jarotrip/"
CITIES = [  # (도시, slug, 항공 도착지 이름(travel.json 노선), 공항 설명)
    ("도쿄", "tokyo", "도쿄", "나리타·하네다 공항"),
    ("후쿠오카", "fukuoka", "후쿠오카", "후쿠오카 공항(시내까지 지하철 5분)"),
    ("오사카", "osaka", "오사카", "간사이 국제공항"),
    ("나고야", "nagoya", "나고야", "주부 국제공항"),
    ("삿포로", "sapporo", "삿포로", "신치토세 공항"),
    ("히로시마", "hiroshima", "히로시마", "히로시마 공항"),
    ("교토", "kyoto", "오사카", "간사이 국제공항(교토까지 특급 약 75분)"),
    ("가고시마", "kagoshima", "가고시마", "가고시마 공항"),
]
DOSES = ["2.5", "5", "7.5", "10", "12.5", "15"]

C = json.load(open(os.path.join(ROOT, "clinics.json")))
T = json.load(open(os.path.join(ROOT, "travel.json")))
H = C["header"]
ix = {h: i for i, h in enumerate(H)}
e = lambda s: html.escape(str(s if s is not None else ""))
fmt = lambda n: f"{int(n):,}"
FX = (T.get("fx") or {}).get("jpy100krw")


def clinic_rows(city):
    rows = [r for r in C["rows"] if r[ix["도시"]] == city]
    rows.sort(key=lambda r: (r[ix["1개월 2.5mg"]] is None, r[ix["1개월 2.5mg"]] or 0))
    return rows


def table(rows):
    out = []
    for r in rows:
        p = r[ix["1개월 2.5mg"]]
        won = f" <small>≈{round(p*FX/100/10000,1)}만원</small>" if p and FX else ""
        prices = " · ".join(f"{d}mg ¥{fmt(r[ix['1개월 '+d+'mg']])}" for d in DOSES if r[ix["1개월 " + d + "mg"]])
        url = r[ix["공식 URL"]]
        out.append(f"""<article class="c"><h3>{e(r[ix['병원명']])}</h3>
<p class="big">2.5mg 1개월 {('¥'+fmt(p)+won) if p else '가격 확인 필요'}</p>
<p>{e(prices) or '용량별 가격 확인 필요'}</p>
<ul><li>한국어: {e(r[ix['한국어 지원']]) or '–'}</li><li>관광객 처방: {e(r[ix['관광객 처방']]) or '–'}</li><li>예약: {e(r[ix['예약 상황']]) or '–'}</li><li>위치: {e(r[ix['주소']]) or '–'}</li></ul>
{f'<a href="{e(url)}" rel="nofollow noopener" target="_blank">병원 공식 사이트</a>' if url else ''}</article>""")
    return "\n".join(out)


def fares(dest):
    rs = [r for r in T["rows"] if str(r[1]).endswith("→" + dest) and r[3]]
    rs.sort(key=lambda r: r[3])
    if not rs:
        return "<p>운임 수집 중이에요.</p>"
    return "<ul>" + "".join(f"<li>{e(r[1])} {e(r[2])} 편도 ₩{fmt(r[3])}~ ({e(r[5])})</li>" for r in rs[:4]) + "</ul>"


PAGE = """<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{city} 마운자로 병원 가격 비교 (한국어 상담) · 항공권까지 | 자로트립</title>
<meta name="description" content="{city} 마운자로 처방 병원 {n}곳의 2.5mg~15mg 용량별 가격을 원화로 비교하고, 한국→{city} 항공권 최저가와 숙소까지 한 번에. 스시자로 원정 준비, 매일 자동 갱신.">
<link rel="canonical" href="{base}city/{slug}.html">
<meta property="og:type" content="website"><meta property="og:site_name" content="자로트립">
<meta property="og:title" content="{city} 마운자로 병원 가격 비교 | 자로트립">
<meta property="og:description" content="{city} 한국어 상담 병원 {n}곳 용량별 가격 + 항공권 최저가, 매일 자동 갱신">
<meta property="og:url" content="{base}city/{slug}.html"><meta property="og:image" content="{base}icons/icon-512.png">
<link rel="icon" type="image/png" sizes="32x32" href="../icons/favicon-32.png">
<script type="application/ld+json">{ld}</script>
<style>
:root{{color-scheme:light dark;--ink:light-dark(#111,#f2f2f2);--mute:light-dark(#666,#9a9a9a);--line:light-dark(#e3e3e3,#2a2a2a);--red:#e4002b}}
body{{margin:0;word-break:keep-all;font:16px/1.6 system-ui,-apple-system,"Noto Sans KR",sans-serif;color:var(--ink);background:light-dark(#fff,#0e0e0e)}}
main{{max-width:760px;margin:0 auto;padding:16px 18px 60px}}
header a{{font-weight:800;color:var(--ink);text-decoration:none;font-size:20px}}
h1{{font-size:28px;line-height:1.25;margin:18px 0 8px;border-top:4px solid var(--ink);padding-top:14px}}
h2{{font-size:20px;margin:28px 0 8px;border-bottom:3px solid var(--ink);padding-bottom:4px}}
h3{{margin:0 0 4px;font-size:17px}} .c{{border-bottom:1px solid var(--line);padding:14px 0}}
.big{{font-size:19px;font-weight:800;margin:0}} .c p,.c ul{{margin:4px 0}} .c ul{{padding-left:18px;color:var(--mute);font-size:14px}}
.cta{{display:block;background:var(--ink);color:light-dark(#fff,#111);text-align:center;padding:14px;font-weight:800;text-decoration:none;margin:18px 0}}
.mute,small{{color:var(--mute)}} a{{color:inherit}} .note{{background:light-dark(#f4f4f4,#1a1a1a);padding:12px 14px;font-size:14px}}
nav.cities a{{display:inline-block;margin:0 10px 6px 0}}
</style></head><body><main>
<header><a href="../">자로트립</a></header>
<h1>{city} 마운자로 병원 가격 비교</h1>
<p>{city}에서 한국어로 상담되는 마운자로 처방 병원 <b id="cnt">{n}곳</b>의 용량별 가격(1개월 4펜, 약값+진찰료)을 엔화와 원화로 모았어요. 가격은 매일 아침 자동으로 다시 확인해요. <span class="mute" id="upd">기준일 {upd}</span></p>
<a class="cta" href="../?city={city_q}#plan">{city} 병원 + 항공 + 숙소 한 번에 짜기 →</a>
<h2>{city} 병원별 가격</h2>
<div id="list">{table}</div>
<h2>한국 → {city} 가는 길</h2>
<p>도착 공항: {airport}</p>
<div id="fares">{fares}</div>
<p><a href="../#travel">날짜로 항공권·배편 최저가 찾기 →</a></p>
<h2>가져올 때 알아둘 점</h2>
<div class="note"><ul>
<li>2026년 11월 12일부터 해외에서 정상 처방·구입한 의약품은 <b>본인 치료용</b>에 한해 휴대 반입할 수 있고, 마운자로 펜은 3개월 투여량(최대 12개)까지예요. 처방 관련 서류를 챙기세요.</li>
<li>반입한 약을 다른 사람에게 팔거나 넘기는 것, 대신 사다 주는 것은 약사법 위반이 될 수 있어요.</li>
<li>마운자로는 전문의약품이에요. 처방 여부와 용량은 진찰한 의사가 정하고, 냉장 보관이 필요해요.</li>
<li>가격·예약 상황은 수시로 바뀌니 예약 전에 병원에 직접 확인하세요.</li></ul></div>
<h2>다른 도시</h2>
<nav class="cities">{others}</nav>
<p class="mute"><a href="../#about">자로트립 소개</a> · <a href="../#clinics">전체 병원 목록</a></p>
</main>
<script>
(async()=>{{try{{
const CITY={city_js},DOSES={doses};
const [c,t]=await Promise.all([fetch('../clinics.json',{{cache:'no-store'}}).then(r=>r.json()),fetch('../travel.json',{{cache:'no-store'}}).then(r=>r.json())]);
const H=c.header,I=k=>H.indexOf(k),esc=s=>String(s??'').replace(/[&<>"]/g,m=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}})[m]),f=n=>Number(n).toLocaleString('ko-KR');
const fx=t.fx&&t.fx.jpy100krw;
const rows=c.rows.filter(r=>r[I('도시')]===CITY).sort((a,b)=>(a[I('1개월 2.5mg')]==null)-(b[I('1개월 2.5mg')]==null)||(a[I('1개월 2.5mg')]||0)-(b[I('1개월 2.5mg')]||0));
if(!rows.length)return;
document.getElementById('list').innerHTML=rows.map(r=>{{const p=r[I('1개월 2.5mg')],u=r[I('공식 URL')];
const ps=DOSES.filter(d=>r[I('1개월 '+d+'mg')]).map(d=>d+'mg ¥'+f(r[I('1개월 '+d+'mg')])).join(' · ');
return `<article class="c"><h3>${{esc(r[I('병원명')])}}</h3><p class="big">2.5mg 1개월 ${{p?'¥'+f(p)+(fx?` <small>≈${{(p*fx/100/10000).toFixed(1)}}만원</small>`:''):'가격 확인 필요'}}</p><p>${{esc(ps)||'용량별 가격 확인 필요'}}</p><ul><li>한국어: ${{esc(r[I('한국어 지원')])||'–'}}</li><li>관광객 처방: ${{esc(r[I('관광객 처방')])||'–'}}</li><li>예약: ${{esc(r[I('예약 상황')])||'–'}}</li><li>위치: ${{esc(r[I('주소')])||'–'}}</li></ul>${{u?`<a href="${{esc(u)}}" rel="nofollow noopener" target="_blank">병원 공식 사이트</a>`:''}}</article>`}}).join('');
document.getElementById('cnt').textContent=rows.length+'곳';
document.getElementById('upd').textContent='기준일 '+c.updatedAt;
}}catch(e){{}}}})();
</script>
<script>document.addEventListener('click',e=>{{const a=e.target.closest('a');if(!a||!window.goatcounter||!window.goatcounter.count)return;const h=a.getAttribute('href')||'';const p=a.classList.contains('cta')?'city/cta':/^http/.test(h)?'out/site:'+new URL(a.href).hostname:null;if(p)window.goatcounter.count({{path:p,title:p,event:true}})}},true);</script>
<script data-goatcounter="https://jarotrip.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
</body></html>
"""

os.makedirs(os.path.join(ROOT, "city"), exist_ok=True)
built = []
for city, slug, dest, airport in CITIES:
    rows = clinic_rows(city)
    if not rows:
        continue
    built.append((city, slug))
for city, slug, dest, airport in CITIES:
    rows = clinic_rows(city)
    if not rows:
        continue
    others = " ".join(f'<a href="{s}.html">{e(c)} 마운자로</a>' for c, s in built if s != slug)
    ld = json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "자로트립", "item": BASE},
        {"@type": "ListItem", "position": 2, "name": f"{city} 마운자로 병원 가격", "item": f"{BASE}city/{slug}.html"}]}, ensure_ascii=False)
    page = PAGE.format(city=e(city), slug=slug, base=BASE, n=len(rows), upd=e(C.get("updatedAt")), table=table(rows),
                       fares=fares(dest), airport=e(airport), others=others, ld=ld,
                       city_q=html.escape(city), city_js=json.dumps(city, ensure_ascii=False), doses=json.dumps(DOSES))
    open(os.path.join(ROOT, "city", slug + ".html"), "w").write(page)

today = datetime.date.today().isoformat()
urls = [BASE] + [f"{BASE}city/{s}.html" for _, s in built]
open(os.path.join(ROOT, "sitemap.xml"), "w").write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls) + "</urlset>\n")
print("built", [s for _, s in built])


# ---------------------------------------------------------------------------
# 추가 검색용 페이지: 총비용 비교(cost.html) · 대마도(city/tsushima.html) · 반입 FAQ(faq.html)
# 매일 데이터가 바뀐 뒤 .github/workflows/daily-seo.yml 이 이 스크립트를 다시 돌려
# 검색 로봇이 읽는 HTML 본문과 sitemap 날짜를 최신으로 맞춘다.
# ---------------------------------------------------------------------------
UPD = C.get("updatedAt") or today
WON = lambda yen: round(yen * FX / 100) if FX else None
man = lambda won: f"{won/10000:.1f}만원"

CSS = """:root{color-scheme:light dark;--ink:light-dark(#111,#f2f2f2);--mute:light-dark(#666,#9a9a9a);--line:light-dark(#e3e3e3,#2a2a2a);--red:#e4002b}
body{margin:0;word-break:keep-all;font:16px/1.6 system-ui,-apple-system,"Noto Sans KR",sans-serif;color:var(--ink);background:light-dark(#fff,#0e0e0e)}
main{max-width:760px;margin:0 auto;padding:16px 18px 60px}
header a{font-weight:800;color:var(--ink);text-decoration:none;font-size:20px}
h1{font-size:28px;line-height:1.25;margin:18px 0 8px;border-top:4px solid var(--ink);padding-top:14px}
h2{font-size:20px;margin:28px 0 8px;border-bottom:3px solid var(--ink);padding-bottom:4px}
h3{margin:0 0 4px;font-size:17px} .c{border-bottom:1px solid var(--line);padding:14px 0}
.big{font-size:19px;font-weight:800;margin:0} .c p,.c ul{margin:4px 0} .c ul{padding-left:18px;color:var(--mute);font-size:14px}
.cta{display:block;background:var(--ink);color:light-dark(#fff,#111);text-align:center;padding:14px;font-weight:800;text-decoration:none;margin:18px 0}
.mute,small{color:var(--mute)} a{color:inherit} .note{background:light-dark(#f4f4f4,#1a1a1a);padding:12px 14px;font-size:14px}
nav.cities a{display:inline-block;margin:0 10px 6px 0}
.sc{overflow-x:auto} table{border-collapse:collapse;width:100%;min-width:560px;font-size:15px}
th,td{padding:9px 8px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top} th{font-size:13px;color:var(--mute)}
td.n{font-weight:800;white-space:nowrap} dt{font-weight:800;margin-top:16px} dd{margin:4px 0 0}"""

GC = """<script data-goatcounter="https://jarotrip.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>"""


def page(path, title, desc, ogt, ld_list, body):
    up = "../" if "/" in path else ""
    url = BASE + path
    ld = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld_list)
    html_ = f"""<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article"><meta property="og:site_name" content="자로트립">
<meta property="og:title" content="{e(ogt)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}icons/icon-512.png">
<meta property="article:modified_time" content="{e(UPD)}">
<link rel="icon" type="image/png" sizes="32x32" href="{up}icons/favicon-32.png">
{ld}
<style>{CSS}</style></head><body><main>
<header><a href="{up}">자로트립</a></header>
{body}
<h2>더 보기</h2>
<nav class="cities"><a href="{up}cost.html">도시별 총비용 비교</a> <a href="{up}faq.html">반입 규정 FAQ</a> <a href="{up}city/tsushima.html">대마도</a> {" ".join(f'<a href="{up}city/{s}.html">{e(c)}</a>' for c, s in built)}</nav>
<p class="mute">정보 제공용 페이지예요. 마운자로는 전문의약품이라 처방 여부와 용량은 진찰한 의사가 정해요. 가격·운임은 수시로 바뀌니 예약 전 병원과 항공사·선사에서 직접 확인하세요. 기준일 {e(UPD)}</p>
</main>
{GC}
</body></html>
"""
    os.makedirs(os.path.dirname(os.path.join(ROOT, path)) or ROOT, exist_ok=True)
    open(os.path.join(ROOT, path), "w").write(html_)


def crumbs(name, path):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "자로트립", "item": BASE},
        {"@type": "ListItem", "position": 2, "name": name, "item": BASE + path}]}


def latest_fare(route, mode):
    """노선·수단별로 가장 최근 조회일의 최저가(원). 없으면 (None, None)."""
    rs = [r for r in T["rows"] if r[1] == route and r[2] == mode and r[3]]
    if not rs:
        return None, None
    r = max(rs, key=lambda r: r[0])
    return r[3], r[0]


def cheapest_clinic(city):
    rs = [r for r in C["rows"] if r[ix["도시"]] == city and r[ix["1개월 2.5mg"]] and r[ix["관광객 처방"]] == "확인"]
    return min(rs, key=lambda r: r[ix["1개월 2.5mg"]]) if rs else None


# ---- 1) 도시별 총비용 비교 ----
TRIPS = [  # (출발, 도시, 가는 노선, 오는 노선, 수단, 도시 페이지 slug)
    ("서울", "도쿄", "인천/김포→도쿄", "도쿄→인천/김포", "항공", "tokyo"),
    ("서울", "오사카", "인천/김포→오사카", "오사카→인천/김포", "항공", "osaka"),
    ("부산", "후쿠오카", "부산→후쿠오카", "후쿠오카→부산", "배", "fukuoka"),
    ("부산", "후쿠오카", "부산→후쿠오카", "후쿠오카→부산", "항공", "fukuoka"),
    ("부산", "오사카", "부산→오사카", "오사카→부산", "항공", "osaka"),
]
cost_rows = []
for frm, city, go, back, mode, slug in TRIPS:
    cl = cheapest_clinic(city)
    g, gd = latest_fare(go, mode)
    b, bd = latest_fare(back, mode)
    if not (cl and g and b and FX):
        continue
    med = WON(cl[ix["1개월 2.5mg"]])
    cost_rows.append(dict(frm=frm, city=city, mode=mode, slug=slug, clinic=cl[ix["병원명"]], yen=cl[ix["1개월 2.5mg"]],
                          med=med, go=g, back=b, total=med + g + b))
cost_rows.sort(key=lambda x: x["total"])

if cost_rows:
    best = cost_rows[0]
    trs = "".join(
        f"<tr><td>{e(x['frm'])} → <a href=\"city/{x['slug']}.html\">{e(x['city'])}</a><br><small>{e(x['mode'])}</small></td>"
        f"<td class=n>{man(x['total'])}</td><td>{man(x['med'])}<br><small>{e(x['clinic'])} ¥{fmt(x['yen'])}</small></td>"
        f"<td>{man(x['go'] + x['back'])}<br><small>가는 편 ₩{fmt(x['go'])} + 오는 편 ₩{fmt(x['back'])}</small></td></tr>"
        for x in cost_rows)
    body = f"""<h1>일본 마운자로 처방 여행 총비용 비교</h1>
<p>마운자로 2.5mg 1개월분(4펜) 최저가 병원과 왕복 교통비를 합친 <b>1인 총비용</b>을 도시별로 비교했어요. {e(UPD)} 기준으로 가장 적게 드는 경로는 <b>{e(best['frm'])} → {e(best['city'])}({e(best['mode'])})</b>, 약 <b>{man(best['total'])}</b>이에요.</p>
<div class="sc"><table><thead><tr><th>경로</th><th>총비용</th><th>병원 (2.5mg 1개월)</th><th>왕복 교통</th></tr></thead><tbody>{trs}</tbody></table></div>
<div class="note"><ul>
<li>병원비는 관광객 처방이 확인된 병원 가운데 2.5mg 1개월분(약값+진찰료) 최저가를, 그날 환율(100엔 ≈ {FX:,.0f}원)로 바꾼 값이에요.</li>
<li>교통비는 성인 1인 편도 최저가(앞으로 두 달 안에서 가장 싼 날)를 가는 편·오는 편 따로 더한 값이라 실제 왕복 날짜와 다를 수 있어요. 유류할증료·항만세 등이 따로 붙을 수 있어요.</li>
<li>숙박비·현지 교통비·영문 처방 증명서 비용은 넣지 않았어요. 숙소까지 넣은 계산은 <a href="./#plan">여행 짜기</a>에서 할 수 있어요.</li>
</ul></div>
<a class="cta" href="./#plan">출발지·날짜로 내 총비용 계산하기 →</a>"""
    faq_ld = {"@context": "https://schema.org", "@type": "Dataset", "name": "일본 마운자로 처방 여행 도시별 총비용",
              "description": "마운자로 2.5mg 1개월분 최저가와 한국↔일본 왕복 교통 최저가를 합친 1인 총비용", "dateModified": UPD,
              "url": BASE + "cost.html", "inLanguage": "ko", "creator": {"@type": "Organization", "name": "자로트립"}}
    page("cost.html", f"일본 마운자로 처방 여행 총비용 비교 ({UPD[:7].replace('-', '년 ')}월) · 도쿄·오사카·후쿠오카 | 자로트립",
         f"마운자로 2.5mg 1개월 최저가 병원 + 왕복 항공·배편 최저가를 합친 1인 총비용을 도시별로 비교. 현재 최저는 {best['frm']}→{best['city']} 약 {man(best['total'])}. 매일 자동 갱신.",
         "일본 마운자로 처방 여행 도시별 총비용 비교", [crumbs("도시별 총비용 비교", "cost.html"), faq_ld], body)

# ---- 2) 대마도 ----
tsu = [r for r in C["rows"] if "대마도" in " ".join(str(r[ix[k]] or "") for k in ("온라인·호텔 배송", "예약 상황", "비고"))]
tsu.sort(key=lambda r: (r[ix["1개월 2.5mg"]] is None, r[ix["1개월 2.5mg"]] or 0))
ferry, fd = latest_fare("부산→대마도", "배")
body = f"""<h1>대마도 마운자로 처방 · 숙소 배송 병원과 배편</h1>
<p>대마도(쓰시마)에는 한국어로 처방받을 수 있는 병원이 없어요. 대신 일본 병원의 <b>온라인 진료</b>로 처방받고 대마도 숙소나 우체국·영업소에서 약을 받는 방법이 있어요. 대마도로 보내 준다고 알려진 병원 <b>{len(tsu)}곳</b>을 모았어요. <span class="mute">기준일 {e(UPD)}</span></p>
<a class="cta" href="../?city=%EB%8C%80%EB%A7%88%EB%8F%84#plan">부산 → 대마도 배편 + 병원 한 번에 짜기 →</a>
<h2>대마도로 배송되는 병원</h2>
{table(tsu) if tsu else '<p>확인된 병원을 다시 모으는 중이에요.</p>'}
<h2>부산 → 대마도 배편</h2>
<p>부산 국제여객터미널에서 히타카쓰까지 약 1시간 10~30분, 이즈하라까지 약 2시간 10~40분 걸려요. {('최근 확인한 편도 운임은 ₩' + fmt(ferry) + '~ (' + e(fd) + ' 조회)예요. ') if ferry else ''}유류할증료·부두세·일본 현지 납부금이 따로 붙는 경우가 많아요.</p>
<p><a href="../#travel">날짜로 배편 최저가 찾기 →</a></p>
<h2>알아둘 점</h2>
<div class="note"><ul>
<li>배송에는 보통 며칠이 걸리고, 병원마다 받을 수 있는 곳(호텔 프런트·우체국·야마토 영업소)과 중단 여부가 자주 바뀌어요. 위 목록의 메모를 보고 예약 전에 병원에 꼭 확인하세요.</li>
<li>냉장 보관이 필요한 약이라 받는 시점과 귀국 배편 시간을 맞추세요.</li>
<li>본인 치료용으로 3개월 투여량(펜 최대 12개)까지 직접 휴대해 들여올 수 있어요. 자세한 내용은 <a href="../faq.html">반입 규정 FAQ</a>를 보세요.</li>
</ul></div>"""
page("city/tsushima.html", "대마도 마운자로 처방 (온라인 진료 · 숙소 배송) 병원과 부산 배편 | 자로트립",
     f"대마도(쓰시마) 숙소로 마운자로를 배송해 주는 일본 온라인 진료 병원 {len(tsu)}곳의 가격과 수령 방법, 부산→대마도 배편 운임까지. 매일 자동 갱신.",
     "대마도 마운자로 처방 · 숙소 배송 병원", [crumbs("대마도 마운자로", "city/tsushima.html")], body)

# ---- 3) 반입 규정 FAQ ----
FAQ = [
    ("일본에서 처방받은 마운자로를 한국에 가져올 수 있나요?",
     "2026년 11월 12일부터 해외에서 정상적으로 처방·구매한 자가 치료용 의약품은 본인이 직접 휴대해 들여올 수 있어요. 우편이나 해외 직구로 받는 것은 해당하지 않아요."),
    ("얼마나 가져올 수 있나요?",
     "본인 치료용 3개월 투여량까지예요. 주 1회 맞는 마운자로 펜은 최대 12개예요. 처방전이나 영문 처방 증명서 등 정상 처방을 보여 줄 서류를 챙기세요."),
    ("여러 번 가서 사 와도 되나요?",
     "같은 약을 자주 반복해서 들여오는 것은 원칙적으로 허용되지 않아요. 식약처는 출입국·해외 결제 이력 등으로 반복 반입을 살피고 통관을 보류할 수 있다고 밝혔어요."),
    ("가족이나 지인 것까지 사다 줘도 되나요?",
     "안 돼요. 들여온 약을 다른 사람에게 팔거나 넘기는 것은 약사법 위반으로 5년 이하 징역 또는 5,000만 원 이하 벌금에 처해질 수 있어요."),
    ("일본에서는 누구나 처방받을 수 있나요?",
     "일본에서 마운자로의 허가 효능은 2형 당뇨병이고, 체중 관리 목적은 건강보험이 적용되지 않는 자비 진료예요. 처방 여부와 용량은 진찰한 의사가 정해요. 병원마다 관광객 처방 여부가 다르니 예약 전에 확인하세요."),
    ("부작용이 생기면 보상을 받을 수 있나요?",
     "해외에서 처방·구매한 의약품은 국내 의약품 부작용 피해구제 대상이 아니에요. 이상 증상이 있으면 바로 의료기관을 찾으세요."),
    ("비행기나 배에서 어떻게 보관하나요?",
     "냉장 보관이 필요한 약이에요. 보냉팩과 함께 기내·객실로 직접 들고 타고, 위탁 수하물로 부치지 마세요. 항공사마다 보냉제 규정이 다르니 미리 확인하세요."),
    ("어느 도시가 가장 저렴한가요?",
     "병원비와 왕복 교통비를 합친 도시별 1인 총비용을 매일 계산해 '도시별 총비용 비교' 페이지에 올려요."),
]
faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
dl = "".join(f"<dt>{e(q)}</dt><dd>{e(a)}</dd>" for q, a in FAQ).replace(
    "&#x27;도시별 총비용 비교&#x27; 페이지", '<a href="cost.html">도시별 총비용 비교</a> 페이지')
body = f"""<h1>일본 마운자로 한국 반입 규정 FAQ</h1>
<p>일본에서 처방받은 마운자로를 한국에 가져올 때 자주 묻는 질문을 정리했어요. 규정은 바뀔 수 있으니 출국 전에 식품의약품안전처·관세청 안내를 다시 확인하세요.</p>
<dl>{dl}</dl>
<a class="cta" href="./#plan">병원 + 항공 + 숙소 한 번에 짜기 →</a>"""
page("faq.html", "일본 마운자로 한국 반입 규정 FAQ (3개월분 · 휴대 반입 · 주의사항) | 자로트립",
     "일본에서 처방받은 마운자로를 한국에 가져올 수 있는지, 몇 개까지인지, 반복 반입·재판매 처벌, 부작용 피해구제, 냉장 보관까지 자주 묻는 질문 정리.",
     "일본 마운자로 한국 반입 규정 FAQ", [crumbs("반입 규정 FAQ", "faq.html"), faq_ld], body)

# ---- sitemap 다시 쓰기 (추가 페이지 포함) ----
extra = (["cost.html"] if cost_rows else []) + ["faq.html", "city/tsushima.html"]
urls = [BASE] + [BASE + p for p in extra] + [f"{BASE}city/{s}.html" for _, s in built]
open(os.path.join(ROOT, "sitemap.xml"), "w").write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls) + "</urlset>\n")
print("extra", extra)
