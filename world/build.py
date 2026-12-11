#!/usr/bin/env python3
"""맥주의 세계 페이지 생성기.

    python3 build.py        # data.py → ../index.html (사이트 첫 화면이자 중심 페이지)

내용은 data.py, 화면은 이 파일. 잔·배지·차트는 모두 직접 그린 SVG이며
실제 브랜드 로고 이미지는 쓰지 않는다.
"""
import math, os
from data import FAMILIES, STYLES, BRANDS, GROUPS, SOURCES, SRM_HEX

HERE = os.path.dirname(os.path.abspath(__file__))
FAM = {f['id']: f for f in FAMILIES}


def srm_hex(v):
    return SRM_HEX[max(1, min(40, int(round(v))))]


def fmt(v):
    return ('%g' % v)

# ── 잔 그림 ────────────────────────────────────────────────
# (y, 반폭) 프로파일. viewBox 0 0 40 64, 가운데 x=20.
GLASS = {
    'flute':   dict(p=[(5, 10.5), (54, 5)], base='foot', top=5),
    'pint':    dict(p=[(6, 12.5), (58, 9)], top=6),
    'nonic':   dict(p=[(6, 11.5), (11, 12.6), (16, 11.7), (58, 9)], top=6),
    'tumbler': dict(p=[(20, 11.5), (58, 10.5)], top=20),
    'stange':  dict(p=[(8, 7), (58, 7)], top=8),
    'weizen':  dict(p=[(4, 10), (10, 11), (18, 10), (30, 7.4), (44, 6.6), (52, 7.2), (58, 8)], top=4),
    'tulip':   dict(p=[(10, 9.2), (14, 10.6), (22, 12.2), (30, 11.6), (37, 8.6), (42, 4.5)], base='stem', stem=42, top=10),
    'chalice': dict(p=[(12, 13.5), (20, 13), (27, 11), (33, 7), (36, 3.5)], base='stem', stem=36, top=12),
    'mug':     dict(p=[(10, 11.5), (58, 11.5)], handle=True, top=10),
}


def _hw(p, y):
    if y <= p[0][0]:
        return p[0][1]
    for (y1, w1), (y2, w2) in zip(p, p[1:]):
        if y1 <= y <= y2:
            return w1 + (w2 - w1) * (y - y1) / (y2 - y1)
    return p[-1][1]


def _band(p, ya, yb, inset=0):
    ys = [ya] + [y for y, _ in p if ya < y < yb] + [yb]
    left = [(20 - _hw(p, y) + inset, y) for y in ys]
    right = [(20 + _hw(p, y) - inset, y) for y in reversed(ys)]
    return ' '.join('%.1f,%.1f' % xy for xy in left + right)


def glass_svg(kind, color, cls='glass', title=None):
    g = GLASS[kind]
    p = g['p']
    top, bot = g['top'], p[-1][0]
    foam_b = top + max(5, (bot - top) * 0.17)
    out = [f'<svg class="{cls}" viewBox="0 0 40 64" aria-hidden="true">']
    out.append(f'<polygon points="{_band(p, foam_b, bot, 1.1)}" fill="{color}"/>')
    out.append(f'<polygon points="{_band(p, top + 1.2, foam_b, 1.1)}" fill="#FFF9EA"/>')
    out.append(f'<polygon points="{_band(p, top, bot)}" fill="none" stroke="#17191B" stroke-width="1.6" stroke-linejoin="round"/>')
    hx = 20 - _hw(p, foam_b + 4) + 3.2
    out.append(f'<line x1="{hx:.1f}" y1="{foam_b + 4:.1f}" x2="{hx:.1f}" y2="{min(bot - 4, foam_b + 18):.1f}" stroke="#fff" stroke-opacity=".55" stroke-width="1.6" stroke-linecap="round"/>')
    if g.get('base') == 'foot':
        out.append(f'<path d="M14 {bot} h12 l2 5 h-16 z" fill="#17191B"/>')
    if g.get('base') == 'stem':
        s = g['stem']
        out.append(f'<path d="M20 {s} V58 M12 60 h16" stroke="#17191B" stroke-width="2.2" stroke-linecap="round" fill="none"/>')
    if g.get('handle'):
        out.append('<path d="M31.5 19 h3 a5 5 0 0 1 5 5 v14 a5 5 0 0 1 -5 5 h-3" fill="none" stroke="#17191B" stroke-width="2.6"/>')
    out.append('</svg>')
    return ''.join(out)

# ── 왕관 마개 배지(로고가 아닌 자체 표기) ─────────────────────


def cap_svg(mono, color):
    n, ro, ri = 21, 27.5, 24.6
    pts = []
    for i in range(n * 2):
        a = math.pi * i / n - math.pi / 2
        r = ro if i % 2 == 0 else ri
        pts.append('%.2f,%.2f' % (28 + r * math.cos(a), 28 + r * math.sin(a)))
    L = len(mono)
    cjk = any(ord(ch) > 0x2E80 for ch in mono)
    fs = {1: 21, 2: 17, 3: 13.5, 4: 11}.get(L, 10)
    if cjk:
        fs = 22
    fam = 'var(--serif)' if cjk else 'var(--mono)'
    return (f'<svg class="cap" viewBox="0 0 56 56" aria-hidden="true">'
            f'<polygon points="{" ".join(pts)}" fill="{color}" stroke="{color}" stroke-width="2.4" stroke-linejoin="round"/>'
            f'<circle cx="28" cy="28" r="20.5" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="1.2"/>'
            f'<text x="28" y="28" dy=".36em" text-anchor="middle" font-family="{fam}" font-weight="700" '
            f'font-size="{fs}" fill="#fff" letter-spacing="-.02em">{mono}</text></svg>')

# ── 구성 요소 ──────────────────────────────────────────────


def bar(v, lo, hi, maxv, label, unit=''):
    l = 100 * lo / maxv
    w = max(2.5, 100 * (hi - lo) / maxv)
    return (f'<div class="meter"><span class="mk">{label}</span>'
            f'<span class="track"><i style="left:{l:.1f}%;width:{w:.1f}%"></i></span>'
            f'<span class="mv">{fmt(lo)}–{fmt(hi)}{unit}</span></div>')


def swatch(lo, hi):
    stops = []
    steps = 6
    for i in range(steps + 1):
        v = lo * (hi / lo) ** (i / steps) if lo > 0 else lo + (hi - lo) * i / steps
        stops.append(f'{srm_hex(v)} {100 * i / steps:.0f}%')
    return (f'<div class="meter"><span class="mk">색 SRM</span>'
            f'<span class="sw" style="background:linear-gradient(90deg,{",".join(stops)})"></span>'
            f'<span class="mv">{fmt(lo)}–{fmt(hi)}</span></div>')


def brand_card(key):
    b = BRANDS[key]
    prods = ''.join(f'<li>{x}</li>' for x in b['products'])
    link = ''
    if b.get('link'):
        href, txt = b['link']
        link = f'<a class="bc-link" href="{href}">{txt} →</a>'
    return f'''<article class="bcard" style="--bc:{b['c']}">
  <header class="bc-head">{cap_svg(b['mono'], b['c'])}
    <div><h4>{b['ko']}</h4><p class="bc-orig">{b['orig']}</p></div>
    <span class="bc-year">{b['year']}</span></header>
  <dl class="bc-meta"><div><dt>고향</dt><dd>{b['place']}</dd></div><div><dt>소속</dt><dd>{b['owner']}</dd></div></dl>
  <ul class="bc-prod">{prods}</ul>
  <p class="bc-fact"><b>이야기</b>{b['fact']}</p>{link}
</article>'''


def style_block(s):
    f = FAM[s['fam']]
    mid = math.sqrt(s['srm'][0] * s['srm'][1])
    col = srm_hex(mid)
    hyb = '<span class="tag hyb">하이브리드</span>' if s.get('hybrid') else ''
    box = ''
    if s.get('box'):
        t, body = s['box']
        box = f'<aside class="mythbox"><b>{t}</b><p>{body}</p></aside>'
    link = ''
    if s.get('link'):
        href, txt = s['link']
        link = f'<a class="st-link" href="{href}">{txt}</a>'
    cards = '\n'.join(brand_card(k) for k in s['brands'])
    return f'''<section class="style" id="{s['id']}">
  <div class="st-head">
    <div class="st-glass" style="--liq:{col}">{glass_svg(s['glass'], col, 'glass big')}</div>
    <div class="st-main">
      <p class="st-kick"><span class="tag fam">{f['name']}</span>{hyb}<span class="bjcp">BJCP {s['bjcp']}</span></p>
      <h3>{s['name']} <small>{s['en']}</small></h3>
      <p class="st-taste">{s['taste']}</p>
      <p class="st-origin">{s['origin']}</p>{link}
    </div>
    <div class="st-meters">
      {swatch(*s['srm'])}
      {bar(0, *s['abv'], 12, '도수 ABV', '%')}
      {bar(0, *s['ibu'], 70, '쓴맛 IBU')}
    </div>
  </div>{box}
  <div class="bgrid">
{cards}
  </div>
</section>'''


def family_section(f):
    styles = [s for s in STYLES if s['fam'] == f['id']]
    chips = ''.join(f'<a href="#{s["id"]}">{s["name"]}</a>' for s in styles)
    blocks = '\n'.join(style_block(s) for s in styles)
    n_br = sum(len(s['brands']) for s in styles)
    return f'''<section class="family" id="fam-{f['id']}" style="--fc:{f['color']};--fs:{f['soft']}">
  <header class="fam-head">
    <p class="fam-no">{f['no']}</p>
    <div><h2>{f['name']} <small>{f['en']}</small></h2>
    <p class="fam-line">{f['line']}</p></div>
    <p class="fam-count"><b>{len(styles)}</b> 스타일 · <b>{n_br}</b> 브랜드</p>
  </header>
  <nav class="fam-chips" aria-label="{f['name']} 스타일">{chips}</nav>
{blocks}
</section>'''

# ── 큰 갈래 카드 ───────────────────────────────────────────


def family_cards():
    out = []
    icon_glass = {'lager': 'flute', 'ale': 'nonic', 'wild': 'tumbler'}
    icon_col = {'lager': srm_hex(3), 'ale': srm_hex(12), 'wild': srm_hex(5)}
    for f in FAMILIES:
        styles = [s for s in STYLES if s['fam'] == f['id']]
        chips = ''.join(f'<a href="#{s["id"]}">{s["name"]}</a>' for s in styles)
        out.append(f'''<article class="fcard" style="--fc:{f['color']};--fs:{f['soft']}">
  <div class="fc-top">{glass_svg(icon_glass[f['id']], icon_col[f['id']], 'glass mid')}
    <div><p class="fc-no">{f['no']} · {f['en']}</p><h3>{f['name']}</h3><p class="fc-line">{f['line']}</p></div></div>
  <dl class="fc-spec"><div><dt>발효</dt><dd>{f['ferment']}</dd></div><div><dt>온도</dt><dd>{f['temp']}</dd></div><div><dt>효모</dt><dd>{f['yeast']}</dd></div></dl>
  <p class="fc-desc">{f['desc']}</p>
  <p class="fc-note">{f['note']}</p>
  <nav class="fc-chips">{chips}</nav>
</article>''')
    return '\n'.join(out)

# ── 색의 띠(히어로 아래) ────────────────────────────────────


def color_strip():
    items = sorted(STYLES, key=lambda s: math.sqrt(s['srm'][0] * s['srm'][1]))
    out = []
    for s in items:
        mid = math.sqrt(s['srm'][0] * s['srm'][1])
        out.append(f'<a class="cs-item" href="#{s["id"]}" style="--fc:{FAM[s["fam"]]["color"]}">'
                   f'{glass_svg(s["glass"], srm_hex(mid), "glass")}<span>{s.get("short", s["name"])}</span></a>')
    return ''.join(out)

# ── 스타일 지도(산점도) ─────────────────────────────────────
# 대표점(대략의 전형): 라벨이 겹치지 않도록 손으로 정했다. 범위선은 BJCP 수치.
REP = {
    'pils': (3.6, 36, 'r'), 'helles': (4.2, 19, 'r'), 'palelager': (2.5, 16, 't'),
    'amber': (12, 24, 'r'), 'dark': (24, 27, 'r'), 'bock': (14, 20, 'b'),
    'weiss': (4.2, 11, 'r'), 'wit': (2.8, 9, 'b'), 'ipa': (9, 52, 'r'),
    'stout': (34, 36, 'l'), 'abbey': (7, 24, 'b'), 'saison': (8.3, 33, 'r'),
    'hybrid': (5.2, 32, 't'), 'lambic': (4.5, 4, 'r'),
}


def style_map():
    W, H, L, R, T, B = 1040, 520, 64, 28, 24, 70
    xmin, xmax, ymax = 2, 40, 75

    def X(v):
        return L + (math.log(v) - math.log(xmin)) / (math.log(xmax) - math.log(xmin)) * (W - L - R)

    def Y(v):
        return T + (1 - v / ymax) * (H - T - B)
    o = [f'<svg class="smap" viewBox="0 0 {W} {H}" role="img" aria-labelledby="smap-t smap-d">',
         '<title id="smap-t">맥주 스타일 지도</title>',
         '<desc id="smap-d">가로축은 색(SRM, 오른쪽으로 갈수록 어둡다), 세로축은 쓴맛(IBU). 점은 각 스타일의 대표 위치, 가는 선은 BJCP 2021 범위.</desc>',
         '<defs><linearGradient id="srmg" x1="0" x2="1">']
    for i in range(13):
        v = xmin * (xmax / xmin) ** (i / 12)
        o.append(f'<stop offset="{i / 12:.3f}" stop-color="{srm_hex(v)}"/>')
    o.append('</linearGradient></defs>')
    # 격자
    for v in (0, 15, 30, 45, 60, 75):
        y = Y(v)
        o.append(f'<line x1="{L}" x2="{W - R}" y1="{y:.1f}" y2="{y:.1f}" stroke="#E2DFD6"/>'
                 f'<text x="{L - 10}" y="{y:.1f}" dy=".35em" text-anchor="end" class="ax">{v}</text>')
    for v in (2, 3, 4, 6, 10, 15, 20, 30, 40):
        x = X(v)
        o.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{T}" y2="{H - B}" stroke="#ECE9E1"/>'
                 f'<text x="{x:.1f}" y="{H - B + 40}" text-anchor="middle" class="ax">{v}</text>')
    o.append(f'<rect x="{L}" y="{H - B + 8}" width="{W - L - R}" height="16" rx="8" fill="url(#srmg)"/>')
    o.append(f'<text x="{L}" y="{H - 6}" class="axl">← 밝은 금빛</text>'
             f'<text x="{(L + W - R) / 2:.0f}" y="{H - 6}" text-anchor="middle" class="axl">색 SRM (로그 눈금)</text>'
             f'<text x="{W - R}" y="{H - 6}" text-anchor="end" class="axl">검은색 →</text>')
    o.append(f'<text x="{L}" y="{T - 8}" class="axl">↑ 쓴맛 IBU</text>')
    # 범위선
    for s in STYLES:
        c = FAM[s['fam']]['color']
        x, y, _ = REP[s['id']]
        o.append(f'<g class="rng" stroke="{c}" stroke-opacity=".22" stroke-width="2.5" stroke-linecap="round">'
                 f'<line x1="{X(max(xmin, s["srm"][0])):.1f}" x2="{X(min(xmax, s["srm"][1])):.1f}" y1="{Y(y):.1f}" y2="{Y(y):.1f}"/>'
                 f'<line x1="{X(x):.1f}" x2="{X(x):.1f}" y1="{Y(s["ibu"][0]):.1f}" y2="{Y(min(ymax, s["ibu"][1])):.1f}"/></g>')
    # 점과 라벨
    for s in STYLES:
        c = FAM[s['fam']]['color']
        x, y, side = REP[s['id']]
        cx, cy = X(x), Y(y)
        mid = math.sqrt(s['srm'][0] * s['srm'][1])
        dx, dy, anc = {'r': (14, 0, 'start'), 'l': (-14, 0, 'end'), 't': (0, -18, 'middle'), 'b': (0, 24, 'middle')}[side]
        o.append(f'<a href="#{s["id"]}"><circle cx="{cx:.1f}" cy="{cy:.1f}" r="9" fill="{srm_hex(mid)}" stroke="{c}" stroke-width="3"/>'
                 f'<text x="{cx + dx:.1f}" y="{cy + dy:.1f}" dy=".35em" text-anchor="{anc}" class="pl" fill="{c}">{s["name"]}</text></a>')
    o.append('</svg>')
    return ''.join(o)

# ── 세계 맥주 그룹 ─────────────────────────────────────────


def groups_chart():
    mx = GROUPS[0]['hl']
    out = []
    prev = 0
    for g in GROUPS:
        if g['rank'] - prev > 1 and prev:
            out.append('<li class="gap">⋯ 8~12위 생략 ⋯</li>')
        prev = g['rank']
        w = 100 * g['hl'] / mx
        out.append(f'''<li style="--gc:{g['c']}"><span class="g-rank">{g['rank']}</span>
  <div class="g-body"><p class="g-name"><b>{g['ko']}</b> <small>{g['name']}</small></p>
  <div class="g-bar"><i style="width:{w:.1f}%"></i><span>{fmt(g['hl'])}</span></div>
  <p class="g-brands">{' · '.join(g['brands'])}</p></div></li>''')
    return '\n'.join(out)


def sources():
    return ''.join(f'<li><a href="{u}">{t}</a></li>' for t, u in SOURCES)


# ── 페이지 ────────────────────────────────────────────────
CSS = r'''
:root{--ground:#F7F6F1;--ink:#17191B;--ink-2:#474E54;--ink-3:#868C93;--rule:#E2DFD6;
  --amber:#E9A320;--amber-soft:#FFF3CF;--amber-line:#F0DFA8;--amber-ink:#7A5200;
  --serif:"Noto Serif KR",serif;--sans:"IBM Plex Sans KR","Apple SD Gothic Neo","Malgun Gothic",system-ui,sans-serif;
  --mono:"IBM Plex Mono",ui-monospace,Menlo,monospace;
  --lager:#2B5C9E;--ale:#B4531F;--wild:#8A3B78}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--ground);color:var(--ink);font-family:var(--sans);line-height:1.65;-webkit-font-smoothing:antialiased}
a{color:inherit}
[id]{scroll-margin-top:72px}
.wrap{max-width:1240px;margin:0 auto;padding:0 28px}
.sitebar{position:sticky;top:0;z-index:30;background:rgba(247,246,241,.92);backdrop-filter:blur(10px);border-bottom:1px solid var(--rule)}
.sitebar-in{max-width:1240px;margin:0 auto;padding:0 28px;height:56px;display:flex;align-items:center;justify-content:space-between;gap:20px}
.sb-home{font-family:var(--mono);font-weight:700;font-size:.84rem;letter-spacing:.2em;text-decoration:none;color:var(--ink);white-space:nowrap}
.sb-home i{display:inline-block;width:9px;height:9px;border-radius:50%;background:var(--amber);margin-right:10px}
.sb-right{display:flex;align-items:center;gap:10px;min-width:0}
.sb-nav{display:flex;gap:4px;overflow-x:auto}
.sb-cmp{flex:none;display:inline-flex;align-items:center;gap:6px;padding:8px 16px;border-radius:999px;background:var(--ink);color:#fff;font-size:.9rem;font-weight:700;text-decoration:none;white-space:nowrap}
.sb-cmp:hover,.sb-cmp:focus-visible{background:#0F7A6E;outline:none}
.sb-nav a{font-size:.88rem;font-weight:600;text-decoration:none;color:var(--ink-2);padding:7px 12px;border-radius:999px;white-space:nowrap}
.sb-nav a:hover,.sb-nav a:focus-visible{background:#fff;color:var(--ink);outline:none;box-shadow:inset 0 0 0 1px var(--rule)}
.sb-nav a[aria-current]{background:var(--ink);color:#fff}
.homebtn{display:inline-flex;align-items:center;gap:8px;padding:9px 16px;border-radius:999px;background:#fff;border:1px solid var(--rule);font-size:.86rem;font-weight:700;text-decoration:none;color:var(--ink-2)}
.homebtn:hover{color:var(--ink)}
/* hero */
header.phero{display:grid;grid-template-columns:minmax(0,7fr) minmax(0,5fr);gap:24px 48px;align-items:end;padding:40px 0 30px}
.ph-kicker{font-family:var(--mono);font-size:.8rem;font-weight:700;letter-spacing:.18em;color:var(--ink-3);margin:22px 0 16px}
.phero h1{margin:0;font-family:var(--serif);font-weight:900;font-size:clamp(2.1rem,4.8vw,3.6rem);letter-spacing:-.035em;line-height:1.14;text-wrap:balance}
.phero h1 em{font-style:normal;background:linear-gradient(transparent 62%,var(--amber) 62%,var(--amber) 92%,transparent 92%)}
.phero .sub{margin:18px 0 0;max-width:38em;font-size:1.04rem;color:var(--ink-2)}
.phero .sub b{color:var(--ink)}
.ph-facts{margin:0;display:grid;grid-template-columns:1fr 1fr;background:var(--amber-soft);border:1px solid var(--amber-line);border-radius:14px;overflow:hidden}
.ph-facts div{padding:16px 18px 18px;border-top:1px solid var(--amber-line);border-left:1px solid var(--amber-line);min-width:0}
.ph-facts div:nth-child(-n+2){border-top:0}
.ph-facts div:nth-child(odd){border-left:0}
.ph-facts dt{font-family:var(--serif);font-weight:900;font-size:1.9rem;line-height:1;letter-spacing:-.03em;white-space:nowrap}
.ph-facts dt small{font-family:var(--sans);font-size:.85rem;font-weight:700;color:var(--amber-ink);margin-left:5px;letter-spacing:0}
.ph-facts dd{margin:8px 0 0;font-size:.86rem;line-height:1.5;color:var(--ink-2)}
.ph-facts dd b{color:var(--ink)}
/* color strip */
.cstrip{background:#fff;border:1px solid var(--rule);border-radius:18px;padding:18px 14px 12px;margin:6px 0 0}
.cs-cap{display:flex;justify-content:space-between;gap:12px;font-family:var(--mono);font-size:.74rem;font-weight:700;letter-spacing:.12em;color:var(--ink-3);margin:0 6px 8px}
.cs-row{display:grid;grid-template-columns:repeat(14,minmax(0,1fr));gap:2px;align-items:end}
.cs-item{display:flex;flex-direction:column;align-items:center;gap:6px;text-decoration:none;padding:6px 2px 4px;border-radius:12px}
.cs-item:hover{background:var(--ground)}
.cs-item .glass{width:100%;max-width:52px;height:auto}
.cs-item span{font-size:.74rem;font-weight:700;line-height:1.25;text-align:center;color:var(--fc);word-break:keep-all}
.cs-grad{height:8px;border-radius:4px;margin:8px 6px 0}
/* toc */
.toc{display:flex;flex-wrap:wrap;gap:8px;margin:26px 0 0}
.toc a{display:inline-flex;align-items:center;gap:8px;padding:9px 15px;border-radius:999px;background:#fff;border:1px solid var(--rule);text-decoration:none;font-size:.9rem;font-weight:700;color:var(--ink-2)}
.toc a i{width:10px;height:10px;border-radius:50%;background:var(--c,var(--ink-3))}
.toc a:hover{color:var(--ink);border-color:var(--ink-3)}
/* section heading */
.sec{margin-top:76px}
.sec-h{display:flex;align-items:baseline;gap:14px;border-bottom:2px solid var(--ink);padding-bottom:12px;margin-bottom:22px}
.sec-h .no{font-family:var(--mono);font-size:.82rem;font-weight:700;letter-spacing:.16em;color:var(--ink-3)}
.sec-h h2{flex:1;min-width:0;margin:0;font-family:var(--serif);font-weight:900;font-size:clamp(1.5rem,3vw,2.1rem);letter-spacing:-.03em;line-height:1.2}
.sec-lead{margin:-8px 0 22px;max-width:62em;color:var(--ink-2)}
/* ingredients */
.ingr{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:0 0 18px}
.ingr div{background:#fff;border:1px solid var(--rule);border-radius:14px;padding:14px 16px}
.ingr b{display:block;font-family:var(--serif);font-size:1.15rem;font-weight:900}
.ingr span{font-size:.88rem;color:var(--ink-2)}
.ingr em{font-style:normal;font-family:var(--mono);font-size:.72rem;font-weight:700;letter-spacing:.12em;color:var(--ink-3)}
/* family cards */
.fcards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
.fcard{background:#fff;border:1px solid var(--rule);border-top:6px solid var(--fc);border-radius:16px;padding:20px 20px 18px;display:flex;flex-direction:column}
.fc-top{display:flex;gap:14px;align-items:center}
.fc-top .glass{width:54px;height:auto;flex:none}
.fc-no{margin:0;font-family:var(--mono);font-size:.74rem;font-weight:700;letter-spacing:.14em;color:var(--fc)}
.fcard h3{margin:2px 0 0;font-family:var(--serif);font-weight:900;font-size:1.8rem;letter-spacing:-.03em;line-height:1.1;color:var(--fc)}
.fc-line{margin:4px 0 0;font-weight:700;font-size:.95rem}
.fc-spec{display:grid;grid-template-columns:auto auto 1fr;gap:0;margin:16px 0 0;background:var(--fs);border-radius:10px;overflow:hidden}
.fc-spec div{padding:9px 12px;min-width:0}
.fc-spec div+div{border-left:1px solid #fff}
.fc-spec dt{font-family:var(--mono);font-size:.68rem;font-weight:700;letter-spacing:.12em;color:var(--fc)}
.fc-spec dd{margin:2px 0 0;font-size:.84rem;font-weight:700;line-height:1.35}
.fc-desc{margin:14px 0 0;font-size:.92rem;color:var(--ink-2)}
.fc-desc b{color:var(--ink)}
.fc-note{margin:10px 0 0;font-size:.84rem;color:var(--ink-2);padding:9px 12px;border-left:3px solid var(--fc);background:var(--fs);border-radius:0 8px 8px 0}
.fc-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:auto;padding-top:16px}
.fc-chips a,.fam-chips a{font-size:.82rem;font-weight:700;text-decoration:none;padding:5px 11px;border-radius:999px;background:var(--fs);color:var(--fc);border:1px solid transparent}
.fc-chips a:hover,.fam-chips a:hover{border-color:var(--fc)}
/* style map */
.mapbox{background:#fff;border:1px solid var(--rule);border-radius:18px;padding:18px 16px 10px}
.smap{width:100%;height:auto;display:block}
.smap .ax{font-family:var(--mono);font-size:13px;fill:#868C93}
.smap .axl{font-family:var(--sans);font-size:13px;font-weight:700;fill:#474E54}
.smap .pl{font-family:var(--sans);font-size:16px;font-weight:700;paint-order:stroke;stroke:#fff;stroke-width:5px;stroke-linejoin:round}
.smap a:hover circle{stroke-width:5}
.map-hint{display:none;margin:0 0 6px;font-size:.8rem;font-weight:700;color:var(--ink-3)}
.legend{display:flex;flex-wrap:wrap;gap:8px 18px;margin:10px 6px 4px;font-size:.84rem;color:var(--ink-2)}
.legend span{display:inline-flex;align-items:center;gap:6px}
.legend i{width:12px;height:12px;border-radius:50%;border:3px solid var(--c);background:#fff}
.legend i.ln{width:22px;height:4px;border:0;border-radius:2px;background:var(--ink-3);opacity:.5}
/* family section */
.family{margin-top:84px}
.fam-head{display:grid;grid-template-columns:auto 1fr auto;gap:18px;align-items:end;padding:22px 24px;border-radius:18px;background:var(--fc);color:#fff}
.fam-no{margin:0;font-family:var(--mono);font-weight:700;font-size:2.6rem;line-height:1;opacity:.55}
.fam-head h2{margin:0;font-family:var(--serif);font-weight:900;font-size:clamp(1.8rem,3.6vw,2.6rem);letter-spacing:-.03em;line-height:1.1}
.fam-head h2 small{font-family:var(--mono);font-size:.38em;font-weight:700;letter-spacing:.16em;opacity:.8;margin-left:6px}
.fam-line{margin:6px 0 0;font-weight:600;opacity:.92}
.fam-count{margin:0;font-size:.86rem;opacity:.9;white-space:nowrap}
.fam-count b{font-size:1.2rem}
.fam-chips{display:flex;flex-wrap:wrap;gap:6px;margin:14px 0 0}
.fam-chips a{background:#fff;border-color:var(--rule)}
/* style block */
.style{margin-top:34px;padding-top:30px;border-top:1px dashed #D3CFC3}
.style:first-of-type{border-top:0}
.st-head{display:grid;grid-template-columns:96px minmax(0,1fr) 300px;gap:24px;align-items:start}
.st-glass{background:var(--fs);border-radius:16px;padding:10px 12px;display:flex;justify-content:center}
.st-glass .glass{width:70px;height:auto}
.st-kick{margin:0 0 6px;display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.tag{font-size:.72rem;font-weight:700;padding:2px 9px;border-radius:999px}
.tag.fam{background:var(--fc);color:#fff}
.tag.hyb{background:#0F7A6E;color:#fff}
.bjcp{font-family:var(--mono);font-size:.72rem;font-weight:700;letter-spacing:.06em;color:var(--ink-3)}
.style h3{margin:0;font-family:var(--serif);font-weight:900;font-size:clamp(1.45rem,2.6vw,1.9rem);letter-spacing:-.03em;line-height:1.2;color:var(--fc)}
.style h3 small{font-family:var(--sans);font-size:.5em;font-weight:600;color:var(--ink-3);letter-spacing:0}
.st-taste{margin:8px 0 0;font-weight:700;font-size:1rem}
.st-taste::before{content:"맛 ";font-family:var(--mono);font-size:.72rem;letter-spacing:.1em;color:var(--fc);margin-right:4px}
.st-origin{margin:6px 0 0;font-size:.93rem;color:var(--ink-2);max-width:46em}
.st-link{display:inline-block;margin-top:8px;font-size:.88rem;font-weight:700;color:var(--fc)}
.st-meters{background:#fff;border:1px solid var(--rule);border-radius:14px;padding:12px 14px;display:grid;gap:9px}
.meter{display:grid;grid-template-columns:64px 1fr 64px;gap:10px;align-items:center}
.mk{font-family:var(--mono);font-size:.68rem;font-weight:700;letter-spacing:.06em;color:var(--ink-3);white-space:nowrap}
.mv{font-family:var(--mono);font-size:.8rem;font-weight:700;text-align:right;white-space:nowrap}
.track{position:relative;height:10px;border-radius:5px;background:#EFECE4}
.track i{position:absolute;top:0;bottom:0;border-radius:5px;background:var(--fc)}
.sw{height:14px;border-radius:7px;box-shadow:inset 0 0 0 1px rgba(0,0,0,.08)}
.mythbox{margin:18px 0 0;padding:14px 18px;border-radius:12px;background:var(--amber-soft);border:1px solid var(--amber-line)}
.mythbox b{display:block;font-size:.95rem}
.mythbox b::before{content:"알아두기";font-family:var(--mono);font-size:.68rem;letter-spacing:.12em;color:var(--amber-ink);margin-right:8px}
.mythbox p{margin:4px 0 0;font-size:.9rem;color:var(--ink-2)}
/* brand cards */
.bgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:14px;margin-top:20px}
.bcard{background:#fff;border:1px solid var(--rule);border-radius:16px;padding:16px 16px 14px;display:flex;flex-direction:column;box-shadow:0 1px 2px rgba(23,25,27,.04)}
.bc-head{display:grid;grid-template-columns:52px 1fr auto;gap:12px;align-items:center}
.cap{width:52px;height:52px}
.bcard h4{margin:0;font-size:1.12rem;font-weight:700;letter-spacing:-.02em;line-height:1.25}
.bc-orig{margin:1px 0 0;font-size:.78rem;color:var(--ink-3)}
.bc-year{font-family:var(--mono);font-weight:700;font-size:.9rem;color:var(--bc);background:color-mix(in srgb,var(--bc) 10%,#fff);padding:3px 8px;border-radius:8px}
.bc-meta{margin:12px 0 0;display:grid;gap:3px}
.bc-meta div{display:grid;grid-template-columns:34px 1fr;gap:8px;font-size:.82rem}
.bc-meta dt{font-family:var(--mono);font-size:.66rem;font-weight:700;color:var(--ink-3);padding-top:2px}
.bc-meta dd{margin:0;color:var(--ink-2)}
.bc-prod{list-style:none;margin:10px 0 0;padding:0;display:flex;flex-wrap:wrap;gap:5px}
.bc-prod li{font-size:.78rem;font-weight:700;padding:3px 9px;border-radius:7px;background:var(--ground);border:1px solid var(--rule)}
.bc-fact{margin:12px 0 0;font-size:.86rem;line-height:1.6;color:var(--ink-2);padding-top:10px;border-top:1px solid var(--rule)}
.bc-fact b{display:inline-block;font-size:.7rem;font-weight:700;color:#fff;background:var(--bc);padding:1px 7px;border-radius:5px;margin-right:6px}
.bc-link{margin-top:10px;font-size:.84rem;font-weight:700;color:var(--bc)}
/* groups */
.groups{list-style:none;margin:0;padding:0;display:grid;gap:12px;background:#fff;border:1px solid var(--rule);border-radius:18px;padding:22px}
.groups li{display:grid;grid-template-columns:38px 1fr;gap:12px;align-items:start}
.groups li.gap{display:block;text-align:center;font-family:var(--mono);font-size:.76rem;color:var(--ink-3);letter-spacing:.1em}
.g-rank{font-family:var(--mono);font-weight:700;font-size:1.3rem;color:var(--gc);text-align:right;line-height:1.3}
.g-name{margin:0;font-size:1rem}
.g-name small{font-family:var(--mono);font-size:.74rem;color:var(--ink-3)}
.g-bar{display:flex;align-items:center;gap:10px;margin-top:4px}
.g-bar i{display:block;height:16px;border-radius:4px;background:var(--gc);min-width:4px}
.g-bar span{font-family:var(--mono);font-weight:700;font-size:.86rem;white-space:nowrap}
.g-brands{margin:3px 0 0;font-size:.82rem;color:var(--ink-2)}
.note{font-size:.82rem;color:var(--ink-3);margin:10px 4px 0}
/* korea japan */
.kj{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.kjc{display:flex;flex-direction:column;background:#fff;border:1px solid var(--rule);border-radius:18px;padding:20px;text-decoration:none;transition:transform .15s}
.kjc:hover{transform:translateY(-2px);border-color:var(--ink-3)}
.kjc .k{font-family:var(--mono);font-size:.74rem;font-weight:700;letter-spacing:.14em;color:var(--ink-3)}
.kjc h3{margin:4px 0 0;font-family:var(--serif);font-weight:900;font-size:1.5rem;letter-spacing:-.03em}
.kjc p{margin:8px 0 0;font-size:.9rem;color:var(--ink-2)}
.share{display:flex;height:26px;border-radius:7px;overflow:hidden;margin:16px 0 6px}
.share i{display:flex;align-items:center;justify-content:center;font-style:normal;font-size:.72rem;font-weight:700;color:#fff;white-space:nowrap;overflow:hidden}
.share-l{display:flex;flex-wrap:wrap;gap:4px 12px;font-size:.78rem;color:var(--ink-2)}
.share-l span{display:inline-flex;align-items:center;gap:5px}
.share-l b{width:9px;height:9px;border-radius:2px;display:inline-block}
.kjc .go{margin-top:auto;padding-top:14px;font-weight:700;font-size:.9rem}
/* guide */
.guide{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
.guide div{background:#fff;border:1px solid var(--rule);border-radius:14px;padding:16px 18px}
.guide b{font-family:var(--mono);font-size:.9rem}
.guide p{margin:6px 0 0;font-size:.88rem;color:var(--ink-2)}
.src{columns:2;font-size:.84rem;color:var(--ink-2);padding-left:18px;margin:14px 0 0}
.src a{text-decoration-color:var(--rule)}
.pager{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin-top:56px}
.pager a{display:block;padding:18px 20px;border-radius:14px;background:#fff;border:1px solid var(--rule);text-decoration:none}
.pager a:hover{border-color:var(--ink-3)}
.pager small{display:block;font-family:var(--mono);font-size:.72rem;font-weight:700;letter-spacing:.14em;color:var(--ink-3)}
.pager b{font-size:1.05rem}
.sitefoot{margin-top:56px;border-top:2px solid var(--ink);padding:24px 0 56px;display:flex;justify-content:space-between;gap:12px 40px;flex-wrap:wrap;font-size:.86rem;color:var(--ink-3)}
.sitefoot b{font-family:var(--mono);font-size:.84rem;letter-spacing:.2em;color:var(--ink)}
@media (max-width:860px){
  .sb-nav{display:none}
}
@media (max-width:1000px){
  header.phero{grid-template-columns:1fr}
  .fcards,.kj{grid-template-columns:1fr}
  .st-head{display:flex;flex-wrap:wrap;gap:18px}
  .st-glass{flex:none;width:96px}
  .st-main{flex:1 1 0;min-width:0}
  .st-meters{flex:1 1 100%}
  .cs-row{grid-template-columns:repeat(7,minmax(0,1fr));row-gap:10px}
  .ingr{grid-template-columns:1fr 1fr}
}
@media (max-width:640px){
  .wrap,.sitebar-in{padding-left:16px;padding-right:16px}
  .sb-nav{display:none}
  .sb-cmp{padding:7px 13px;font-size:.84rem}
  .sb-home{font-size:.76rem;letter-spacing:.12em}
  .sb-home i{margin-right:7px}
  .fam-head{grid-template-columns:1fr;gap:8px}
  .fam-no{font-size:1.6rem}
  .st-head{gap:14px}
  .st-glass{width:64px}
  .st-glass{padding:6px}
  .st-glass .glass{width:46px}
  .guide,.pager{grid-template-columns:1fr}
  .src{columns:1}
  .mapbox{overflow-x:auto;padding:14px 10px 8px}
  .smap{min-width:760px}
  .map-hint{display:block}
  .legend{position:sticky;left:0}
  .ph-facts dt{font-size:1.6rem}
  .mapbox{overflow-x:auto;padding:14px 10px 8px}
  .smap{min-width:760px}
  .map-hint{display:block}
}
'''

NAV = ('<a href="archive.html">맥주 계보 아카이브</a>'
       '<a href="origin/korea-import-beer.html">수입맥주 원산지</a>')
CMP = '<a class="sb-cmp" href="genealogy/beer-genealogy.html">한일 맥주 비교 <span aria-hidden="true">→</span></a>'


def share_bar(items):
    bar = ''.join(f'<i style="width:{v}%;background:{c}">{n if v >= 9 else ""}</i>' for n, v, c in items)
    leg = ''.join(f'<span><b style="background:{c}"></b>{n} {v}%</span>' for n, v, c in items)
    return f'<div class="share">{bar}</div><div class="share-l">{leg}</div>'


def page():
    n_brands = sum(len(s['brands']) for s in STYLES)
    jp = share_bar([('아사히', 36, '#D6323C'), ('기린', 34, '#1E8449'), ('산토리', 16, '#7B4FA8'),
                    ('삿포로', 11, '#2274C4'), ('오리온', 1, '#E8862B'), ('기타', 2, '#8A9098')])
    kr = share_bar([('OB', 60, '#C0332F'), ('하이트진로', 30, '#0F7A6E'), ('롯데', 5, '#5B4B9E'), ('크래프트', 5, '#8A9098')])
    toc = ''.join(f'<a href="{h}" style="--c:{c}"><i></i>{t}</a>' for h, t, c in [
        ('#families', '큰 갈래', '#17191B'), ('#map', '스타일 지도', '#E9A320'),
        ('#fam-lager', '라거', '#2B5C9E'), ('#fam-ale', '에일', '#B4531F'), ('#fam-wild', '자연발효', '#8A3B78'),
        ('#groups', '세계 맥주 그룹', '#B8102D'), ('#kj', '한국·일본', '#0F7A6E'), ('#guide', '읽는 법', '#868C93')])
    return f'''<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>맥주의 세계 — 스타일로 읽는 세계의 맥주와 브랜드</title>
<meta name="description" content="라거·에일·자연발효의 큰 갈래, 14개 대표 스타일, 세계 주요 맥주 브랜드 {n_brands}곳의 이력과 재미있는 사실을 한 장에.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500;700&family=IBM+Plex+Sans+KR:wght@400;500;600;700&family=Noto+Serif+KR:wght@700;900&display=swap">
<style>{CSS}</style>
</head>
<body id="top">
<!-- 이 파일은 build.py가 만든다. 내용은 data.py에서 고친다. -->
<div class="sitebar"><div class="sitebar-in">
  <a class="sb-home" href="index.html"><i></i>SK YOPPARATTE LAB</a>
  <div class="sb-right"><nav class="sb-nav" aria-label="바로가기">{NAV}</nav>{CMP}</div>
</div></div>
<div class="wrap">

<header class="phero">
  <div>
    <p class="ph-kicker">주류학개론 · 맥주 · 2026.12 기준</p>
    <h1>한 잔으로 읽는<br><em>맥주의 세계</em></h1>
    <p class="sub">맥주는 효모가 어디서, 몇 도에서 일하느냐로 <b>라거</b>·<b>에일</b>·<b>자연발효</b> 세 갈래로 나뉜다.
    갈래 아래 <b>{len(STYLES)}개 대표 스타일</b>을 색·쓴맛·도수로 보여주고, 스타일마다 세계의 주요 브랜드 <b>{n_brands}곳</b>과 대표 제품, 그리고 알고 마시면 더 재미있는 이야기를 붙였다.</p>
  </div>
  <dl class="ph-facts">
    <div><dt>1516<small>년</small></dt><dd><b>바이에른 순수령.</b> 보리·홉·물만 허용했다. 효모는 정체를 몰라 빠졌다.</dd></div>
    <div><dt>1842<small>년</small></dt><dd><b>첫 황금빛 라거.</b> 체코 플젠의 필스너가 세계 맥주의 표준이 됐다.</dd></div>
    <div><dt>1883<small>년</small></dt><dd><b>순수 효모 배양.</b> 칼스버그 연구소가 길러내 무상으로 나눴다.</dd></div>
    <div><dt>8<small>곳</small></dt><dd><b>트라피스트 인증 양조 수도원.</b> 벨기에 5곳과 네덜란드·이탈리아·영국.</dd></div>
  </dl>
</header>

<div class="cstrip" aria-label="밝은 색부터 어두운 색 순서로 놓은 14개 스타일">
  <p class="cs-cap"><span>밝은 금빛</span><span>스타일을 누르면 해당 설명으로 이동</span><span>검은색</span></p>
  <div class="cs-row">{color_strip()}</div>
  <div class="cs-grad" style="background:linear-gradient(90deg,{srm_hex(2)},{srm_hex(6)},{srm_hex(12)},{srm_hex(20)},{srm_hex(30)},{srm_hex(40)})"></div>
</div>

<nav class="toc" aria-label="이 페이지의 차례">{toc}</nav>

<section class="sec" id="families">
  <div class="sec-h"><span class="no">01</span><h2>큰 갈래: 효모가 정한다</h2></div>
  <p class="sec-lead">맥주의 재료는 네 가지다. 그중 <b>효모</b>가 어떤 종류인지, 몇 도에서 발효하는지에 따라 맛의 방향이 크게 갈린다.</p>
  <div class="ingr">
    <div><em>MALT</em><b>맥아</b><span>싹 틔워 말린 보리·밀. 몸과 단맛, 그리고 색을 만든다. 볶을수록 짙어진다.</span></div>
    <div><em>HOP</em><b>홉</b><span>쓴맛과 꽃·시트러스 향을 더하고, 맥주를 오래 가게 한다.</span></div>
    <div><em>YEAST</em><b>효모</b><span>당을 알코올과 탄산으로 바꾼다. 종류에 따라 갈래가 나뉜다.</span></div>
    <div><em>WATER</em><b>물</b><span>90% 이상. 플젠의 단물과 버턴의 센물이 각 지역 맥주의 성격을 만들었다.</span></div>
  </div>
  <div class="fcards">
{family_cards()}
  </div>
</section>

<section class="sec" id="map">
  <div class="sec-h"><span class="no">02</span><h2>스타일 지도: 색과 쓴맛</h2></div>
  <p class="sec-lead">오른쪽으로 갈수록 어둡고, 위로 갈수록 쓰다. 점은 각 스타일의 대표적인 위치이고, 가는 선은 BJCP 2021 가이드라인이 정한 범위다. 점을 누르면 설명으로 이동한다.</p>
  <div class="mapbox">
    <p class="map-hint">← 지도를 옆으로 밀어서 보세요 →</p>
    {style_map()}
    <div class="legend"><span><i style="--c:var(--lager)"></i>라거</span><span><i style="--c:var(--ale)"></i>에일</span><span><i style="--c:var(--wild)"></i>자연발효</span><span><i class="ln"></i>BJCP 범위</span><span>점 안의 색은 그 스타일의 대표 맥주 색</span></div>
  </div>
</section>

{''.join(family_section(f) for f in FAMILIES)}

<section class="sec" id="groups">
  <div class="sec-h"><span class="no">03</span><h2>누가 세계의 맥주를 만드나</h2></div>
  <p class="sec-lead">2024년 생산량 기준 세계 맥주 그룹 순위(단위: 백만 헥토리터). 위의 브랜드 상당수가 몇몇 거대 그룹 안에 있다. 한국의 <b>오비맥주(카스)</b>도 2014년부터 AB 인베브 소속이다.</p>
  <ol class="groups">
{groups_chart()}
  </ol>
  <p class="note">자료: BarthHaas 보고서(2024년 생산량). *코로나의 미국 판권은 컨스텔레이션 브랜즈가 갖고 있다. 1억 헥토리터는 500ml 캔 약 200억 개.</p>
</section>

<section class="sec" id="kj">
  <div class="sec-h"><span class="no">04</span><h2>한국·일본 맥주는 계보도에서</h2></div>
  <p class="sec-lead">한국과 일본의 대표 맥주는 대부분 <a href="#palelager">페일 라거</a>다. 두 나라의 회사가 어떻게 갈라지고 합쳐졌는지는 계보도에 따로 정리해 두었다.</p>
  <div class="kj">
    <a class="kjc" href="genealogy/beer-genealogy.html#jp"><span class="k">JAPAN · 150년</span><h3>일본 맥주 계보</h3>
      <p>기린·삿포로·아사히·산토리·오리온. 1870년 요코하마의 스프링 밸리 브루어리부터 오늘의 4강 체제까지.</p>{jp}<span class="go">일본 계보도 보기 →</span></a>
    <a class="kjc" href="genealogy/beer-genealogy.html#kr"><span class="k">KOREA · 90년</span><h3>한국 맥주 계보</h3>
      <p>1933년 일본의 두 맥주 자본이 세운 조선맥주(오늘의 하이트진로)와 소화기린맥주(오늘의 OB맥주), 그리고 롯데.</p>{kr}<span class="go">한국 계보도 보기 →</span></a>
    <a class="kjc" href="origin/korea-import-beer.html"><span class="k">IMPORT</span><h3>수입맥주 원산지</h3>
      <p>매대의 수입맥주가 실제로 어느 나라 공장에서 만들어지는지 브랜드별로 따져 봤다.</p><span class="go">수입맥주 원산지 보기 →</span></a>
    <a class="kjc" href="archive.html"><span class="k">ARCHIVE</span><h3>맥주 계보 아카이브</h3>
      <p>계보도, 한일 맥주 판도, 내려받을 수 있는 그림 파일을 한곳에 모아 둔 자료실.</p><span class="go">맥주 계보 아카이브 보기 →</span></a>
  </div>
  <p class="note">점유율 막대는 계보도 페이지에 적힌 수치를 그대로 옮겼다.</p>
</section>

<section class="sec" id="guide">
  <div class="sec-h"><span class="no">05</span><h2>숫자 읽는 법</h2></div>
  <div class="guide">
    <div><b>SRM · 색</b><p>맥주 색을 재는 미국식 단위. 2~4는 밝은 금빛, 10 안팎은 호박색, 30을 넘으면 검은색이다.</p></div>
    <div><b>IBU · 쓴맛</b><p>홉에서 나온 쓴맛 성분의 양. 대중 라거는 10~20, IPA는 40~70. 단맛이 많으면 같은 숫자도 덜 쓰게 느껴진다.</p></div>
    <div><b>ABV · 도수</b><p>알코올 부피 비율. 대부분 4~6%, 벨기에 수도원 에일과 도펠복은 7~12%까지 올라간다.</p></div>
  </div>
  <p class="note">스타일 수치는 BJCP 2021 가이드라인의 범위를 옮겼고, 여러 하위 스타일을 묶은 경우 범위를 합쳤다. 브랜드 정보는 2026년 12월 기준이며, 창업 연도는 회사가 내세우는 연도를 따르되 논란이 있는 것은 본문에 적었다.</p>
  <ol class="src">{sources()}</ol>
</section>

<nav class="pager" aria-label="다른 페이지">
  <a href="archive.html"><small>ARCHIVE</small><b>맥주 계보 아카이브</b></a>
  <a href="genealogy/beer-genealogy.html"><small>JAPAN · KOREA</small><b>한일 맥주 비교 · 계보도</b></a>
  <a href="origin/korea-import-beer.html"><small>ORIGIN</small><b>수입맥주 원산지</b></a>
</nav>

<footer class="sitefoot">
  <span><b>SK YOPPARATTE LAB</b> 제작 · 2026.12.11 작성</span>
  <span>잔 그림과 왕관 배지는 직접 그린 그래픽이며, 각 회사의 로고가 아니다.</span>
</footer>
</div>
</body>
</html>
'''


if __name__ == '__main__':
    with open(os.path.join(HERE, '..', 'index.html'), 'w', encoding='utf-8') as f:
        f.write(page())
    print('wrote index.html (site root)')
