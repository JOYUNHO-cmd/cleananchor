# -*- coding: utf-8 -*-
"""클린앵커 홈페이지 만들기

    python tools/build.py

content_site.py(회사 정보·서비스 글)와 content_cases.py(현장 사례)를 읽어
index.html, about.html, cases.html, contact.html, service-*.html, cases/*.html 을 새로 씁니다.
추가로 설치할 것은 없습니다. 끝에서 빠진 파일과 끊긴 링크를 검사합니다.
"""
import hashlib
import html
import json
import os
import re
import sys
from urllib.parse import urlsplit

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from content_cases import CASES                                   # noqa: E402
from content_site import (CLIPS, COMPARE, COST, FAQ, FILMS, GEAR,  # noqa: E402
                          HOWWEWORK, REGIONS, SERVICES, SITE, STEPS, WORRIES)

S = SITE
TEL = 'tel:' + S['tel'].replace('-', '')
TEL2 = 'tel:' + S['tel2'].replace('-', '')
SMS = 'sms:' + S['tel'].replace('-', '')
SVC = {s['key']: s for s in SERVICES}
BYID = {c['id']: c for c in CASES}
SHORT = dict(wall='외벽', window='유리창', carpet='카페트·잔디', completion='준공', commercial='상업시설', odor='냄새', special='특수')
esc = html.escape
# 광고 부정클릭 방지(SMART IP). 받은 설치 코드 그대로이며, 그쪽 서버가 느려도 홈페이지가 기다리지 않게 async 만 붙였다
SMART = f'''
<!--// smip Start //-->
<script>var smipHomeCode="{S["smartip"]}";</script>
<script src="https://miracleintip.com/smip_log.js" async></script>
<noscript><img src="https://miracleintip.com/ip_collect/insert.html?smipHomeCode={S["smartip"]}" alt="" style="display:none;width:0;height:0" referrerpolicy="unsafe-url"></noscript>
<!--// smip End //-->''' if S['smartip'] else ''


# ───────── 파일 도우미
def p(*a):
    return os.path.join(ROOT, *a)


_size = {}


def webp_size(rel):
    """webp 파일의 가로·세로"""
    if rel not in _size:
        with open(p(rel), 'rb') as f:
            b = f.read(40)
        kind = b[12:16]
        if kind == b'VP8 ':
            _size[rel] = (int.from_bytes(b[26:28], 'little') & 0x3fff, int.from_bytes(b[28:30], 'little') & 0x3fff)
        elif kind == b'VP8L':
            n = int.from_bytes(b[21:25], 'little')
            _size[rel] = ((n & 0x3fff) + 1, ((n >> 14) & 0x3fff) + 1)
        else:
            _size[rel] = (int.from_bytes(b[24:27], 'little') + 1, int.from_bytes(b[27:30], 'little') + 1)
    return _size[rel]


def ver(rel):
    """파일 내용이 바뀌면 주소도 바뀌게 해서, 방문자가 옛 파일을 보지 않게 한다"""
    with open(p(rel), 'rb') as f:
        return rel + '?v=' + hashlib.md5(f.read()).hexdigest()[:8]


# 한 글자 낱말이 줄 끝이나 줄 처음에 홀로 떨어지지 않게 곁의 낱말과 묶는다: '안 되는', '높은 곳', '할 수 있는'
_TAG = re.compile(r'(<(script|style|title|textarea)\b.*?</\2>|<[^>]+>)', re.S)
_PREV = '것|곳|데|뒤|전|후|중|분|날|장|번|층|겹|개|쪽'
_POST = '은|는|이|가|을|를|도|만|에|의|나|께|과|와|이나|부터|까지|으로|에서|에는|에도|마다|처럼|입니다'
_TIE = (re.compile(rf'(?<=[가-힣]) (?=(?:(?:{_PREV})(?:{_POST})?|때(?:는|도|마다|입니다)?|수|지|채|듯)(?![가-힣]))'),   # 앞말에 붙는 말
        re.compile(rf'(?<![\w)’])(?!(?:{_PREV}|때|지|채|듯) )([가-힣]) (?=[가-힣])'),                                    # 뒷말에 붙는 말
        re.compile(r'(?<=[ \xa0]수) (?=[있없])'))


def loosen(w):
    """묶인 말이 여섯 글자를 넘으면 좁은 휴대폰에서 넘치므로 앞에서부터 푼다"""
    if '\xa0' in w and len(re.findall('[가-힣]', w)) > 6:
        a, b = w.split('\xa0', 1)
        return a + ' ' + loosen(b)
    return w


def tie(text):
    part = _TAG.split(text)
    for i in range(0, len(part), 3):
        glued = i and re.match(r'</(em|a|b|i|strong|span)>', part[i - 2])      # 바로 앞 낱말에 붙은 토씨는 낱말로 보지 않는다
        t = ('x' if glued else '') + part[i]
        t = _TIE[1].sub('\\1\xa0', _TIE[0].sub('\xa0', t))
        t = _TIE[2].sub('\xa0', t)[1 if glued else 0:]
        part[i] = re.sub(r'[^\s<>]+(?:\xa0[^\s<>]+)+', lambda m: loosen(m.group()), t)
    return ''.join(x for i, x in enumerate(part) if i % 3 != 2)


def write(rel, text):
    if rel.endswith('.html'):
        text = tie(text)
    os.makedirs(os.path.dirname(p(rel)) or ROOT, exist_ok=True)
    with open(p(rel), 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)


# ───────── 아이콘
ICONS = {
    'phone': '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.13.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.91.34 1.85.57 2.81.7A2 2 0 0 1 22 16.92z" fill="currentColor" stroke="none"/>',
    'msg': '<path d="M21 15a2 2 0 0 1-2 2H8l-5 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/><path d="M8 8h8M8 12h5"/>',
    'kakao': '<path d="M12 3C6.48 3 2 6.54 2 10.9c0 2.8 1.86 5.27 4.66 6.67l-.95 3.5c-.08.31.27.56.54.38l4.16-2.76c.52.06 1.05.1 1.59.1 5.52 0 10-3.54 10-7.89S17.52 3 12 3z" fill="currentColor" stroke="none"/>',
    'youtube': '<path d="M22.5 7.2a2.8 2.8 0 0 0-2-2C18.8 4.8 12 4.8 12 4.8s-6.8 0-8.5.4a2.8 2.8 0 0 0-2 2A29 29 0 0 0 1.1 12c0 1.6.1 3.2.4 4.8a2.8 2.8 0 0 0 2 2c1.7.4 8.5.4 8.5.4s6.8 0 8.5-.4a2.8 2.8 0 0 0 2-2c.3-1.6.4-3.2.4-4.8s-.1-3.2-.4-4.8zM9.8 15.3V8.7l5.7 3.3z" fill="currentColor" stroke="none"/>',
    'insta': '<rect x="3" y="3" width="18" height="18" rx="5.4"/><circle cx="12" cy="12" r="4.1"/><circle cx="17" cy="7" r="1.35" fill="currentColor" stroke="none"/>',
    'blog': '<path fill-rule="evenodd" d="M6.4 2.4h11.2A4.4 4.4 0 0 1 22 6.8v7.6a4.4 4.4 0 0 1-4.4 4.4h-2.7L12 22l-2.9-3.2H6.4A4.4 4.4 0 0 1 2 14.4V6.8a4.4 4.4 0 0 1 4.4-4.4zM8.1 5.4v10h2.4V15a3.5 3.5 0 1 0 0-6V5.4zM12.3 10.6a1.4 1.4 0 1 1 0 2.8 1.4 1.4 0 0 1 0-2.8z" fill="currentColor" stroke="none"/>',
    'mail': '<rect x="2.5" y="4.5" width="19" height="15" rx="2.5"/><path d="m3.5 6.5 8.5 6.5 8.5-6.5"/>',
    'menu': '<path d="M3 6h18M3 12h18M3 18h18"/>',
    'close': '<path d="M5 5l14 14M19 5L5 19"/>',
    'check': '<path d="m4.5 12.5 5 5 10-11"/>',
    'plus': '<path d="M12 5v14M5 12h14"/>',
    'arrow': '<path d="M4 12h15M13 6l6 6-6 6"/>',
    'down': '<path d="m6 9 6 6 6-6"/>',
    'up': '<path d="M12 20V5M6 11l6-6 6 6"/>',
    'pin': '<path d="M12 21.5s7.5-6.3 7.5-12a7.5 7.5 0 0 0-15 0c0 5.7 7.5 12 7.5 12z"/><circle cx="12" cy="9.5" r="2.7"/>',
    'shield': '<path d="M12 2.5 4 5.5v6c0 5 3.4 8.7 8 10 4.6-1.3 8-5 8-10v-6z"/><path d="M12 8v4.5M12 16v.1"/>',
    'play': '<path d="M7 4.5v15l12.5-7.5z" fill="currentColor" stroke="none"/>',
    'pause': '<path d="M8 5v14M16 5v14" stroke-width="4"/>',
    'note': '<rect x="4" y="3" width="16" height="18.5" rx="2.5"/><path d="M8 8.5h8M8 12.5h8M8 16.5h4.5"/>',
    'copy': '<rect x="8.5" y="8.5" width="12" height="12" rx="2"/><path d="M15.5 8.5v-3a2 2 0 0 0-2-2h-8a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h3"/>',
}


def ic(n):
    return f'<svg class="i" aria-hidden="true"><use href="#i-{n}"/></svg>'


CK, PL = ic('check'), ic('plus')

# 회사 채널. 맨 위 띠, 좁은 화면 메뉴, 맨 아래에 이 차례로 놓는다. 휴대폰은 카카오톡이 맨 아래 띠에 늘 있어서 위쪽에서는 뺀다
CHAN = [('youtube', '유튜브'), ('insta', '인스타그램'), ('blog', '블로그'), ('kakao', '카카오톡')]


def chan(k, t, c=''):
    return f'<a class="{c}ch ch-{k}" href="{S[k]}" target="_blank" rel="noopener">{ic(k)}{t}</a>'


def sprite(body):
    used = sorted(set(re.findall(r'href="#i-([a-z]+)"', body)) | {'play', 'pause'})
    return '<svg width="0" height="0" style="position:absolute" aria-hidden="true">' + ''.join(
        f'<symbol id="i-{n}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">{ICONS[n]}</symbol>' for n in used) + '</svg>'


# ───────── 조각
def pic(key, alt, r='', sizes='(max-width:700px) 92vw, 34rem', cls='', eager=False):
    """현장 사진. 화면 크기에 맞는 파일을 브라우저가 고른다"""
    big, small = f'assets/img/case/{key}.webp', f'assets/img/case/{key}-s.webp'
    (w, h), (sw, _) = webp_size(big), webp_size(small)
    c = f' class="{cls}"' if cls else ''
    lazy = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<img{c} src="{r}{small}" srcset="{r}{small} {sw}w, {r}{big} {w}w" sizes="{sizes}" '
            f'width="{w}" height="{h}" alt="{esc(alt)}" {lazy}>')


def clip(key, r='', cap=True, label=None):
    """소리 없는 짧은 반복 영상 (움직이는 사진)"""
    w, h = webp_size(f'assets/video/clip/{key}.webp')
    a = f'{r}assets/video/clip/{key}'
    text = label or CLIPS[key]
    box = (f'<span class="clip" style="aspect-ratio:{w}/{h}"><img src="{a}.webp" width="{w}" height="{h}" alt="{esc(text)}" loading="lazy">'
           f'<video muted loop playsinline preload="none" data-src="{a}.mp4" aria-hidden="true" tabindex="-1"></video></span>')
    if not cap:
        return box
    return f'<figure class="cg" style="--ar:{w / h:.3f}">{box}<figcaption>{esc(text)}</figcaption></figure>'


def compare(key, r='', link=True):
    """손잡이를 밀어 보는 전·후 사진"""
    name, where, cid = COMPARE[key]
    a, b = f'assets/img/compare/{key}-a.webp', f'assets/img/compare/{key}-b.webp'
    w, h = webp_size(a)
    more = f' <a href="{r}cases/{cid}.html">이 현장 자세히 보기 {ic("arrow")}</a>' if link else ''
    return (f'<figure class="cmp-f" style="--ar:{w / h:.3f}"><div class="cmp" data-cmp style="aspect-ratio:{w}/{h}">'
            f'<img src="{r}{b}" width="{w}" height="{h}" alt="작업 후: {esc(where)}" loading="lazy" draggable="false">'
            f'<img class="cmp-a" src="{r}{a}" width="{w}" height="{h}" alt="작업 전: {esc(where)}" loading="lazy" draggable="false">'
            f'<b class="tag tag-a">전</b><b class="tag tag-b">후</b><span class="cmp-bar" aria-hidden="true"><i></i></span>'
            f'<input type="range" min="0" max="100" value="50" aria-label="{esc(where)}: 손잡이를 좌우로 밀어 전후를 비교합니다"></div>'
            f'<figcaption>{esc(where)}{more}</figcaption></figure>')


def first(c, ph):
    return next((x for x in c['photos'] if x[0] == ph), None)


def case_card(c, r='', dup=False):
    a, b = first(c, '전'), first(c, '후')
    sz = '(max-width:700px) 50vw, 13rem'
    if a and b:
        im = (f'<span class="case-p duo">{pic(c["code"] + "-" + str(a[1]), "작업 전: " + a[2], r, sz)}'
              f'{pic(c["code"] + "-" + str(b[1]), "작업 후: " + b[2], r, sz)}<b class="tag tag-a">전</b><b class="tag tag-b">후</b></span>')
    else:
        x = first(c, '후') or first(c, '중')
        im = f'<span class="case-p">{pic(c["code"] + "-" + str(x[1]), x[2], r, "(max-width:700px) 92vw, 24rem")}<b class="tag tag-c">{"작업 후" if x[0] == "후" else "작업 중"}</b></span>'
    d = ' tabindex="-1" aria-hidden="true"' if dup else ''
    return (f'<a class="case" data-svc="{c["svc"]}" href="{r}cases/{c["id"]}.html"{d}>{im}'
            f'<span class="case-t"><small>{esc(c["region"])} · {esc(SVC[c["svc"]]["name"])}</small><strong>{esc(c["title"])}</strong></span></a>')


def film_box(keys, r=''):
    """재생 버튼을 눌러 보는 영상. 여러 개면 오른쪽에 목록이 붙는다"""
    k0 = keys[0]
    w, h = webp_size(f'assets/video/film/{k0}.webp')
    t, sec, _ = FILMS[k0]
    src = f'{r}assets/video/film/{k0}'
    out = [f'<div class="film{" film-one" if len(keys) == 1 else ""}" data-film>',
           f'<div class="film-v" style="--ar:{w / h:.4f}"><video playsinline muted preload="none" poster="{src}.webp" src="{src}.mp4" width="{w}" height="{h}" aria-label="{esc(t)}"></video>',
           f'<button type="button" class="film-play">{ic("play")}<span>영상 보기</span></button></div>']
    if len(keys) > 1:
        out.append('<ol class="film-l">')
        for i, k in enumerate(keys):
            t, sec, _ = FILMS[k]
            w, h = webp_size(f'assets/video/film/{k}.webp')
            lo = ' class="lo"' if w * 4 == h * 3 else ''  # 위에 자막 띠가 있는 영상은 작은 사진에서 띠를 뺀다
            out.append(f'<li><button type="button" data-src="{r}assets/video/film/{k}" data-ar="{w / h:.4f}" aria-pressed="{"true" if i == 0 else "false"}">'
                       f'<img{lo} src="{r}assets/video/film/{k}.webp" width="{w}" height="{h}" alt="" loading="lazy">'
                       f'<span><strong>{esc(t)}</strong><small>{sec}초 영상</small></span></button></li>')
        out.append('</ol>')
    out.append('</div>')
    return ''.join(out)


def films_block(keys, r=''):
    ratio = {round(w / h, 2) for w, h in (webp_size(f'assets/video/film/{k}.webp') for k in keys)}
    if len(ratio) == 1 and len(keys) > 1:
        return film_box(keys, r)
    # 가로 영상과 세로 영상이 섞이면 따로 놓는다
    out = ''
    for k in keys:
        w, h = webp_size(f'assets/video/film/{k}.webp')
        out += f'<figure style="--ar:{w / h:.4f}">{film_box([k], r)}<figcaption>{esc(FILMS[k][0])} ({FILMS[k][1]}초)</figcaption></figure>'
    return f'<div class="films">{out}</div>'


def motion_btn():
    return f'<button type="button" class="btn btn-s btn-line" data-motion>{ic("pause")}<span>움직임 멈추기</span></button>'


def faq_list(items):
    num = f'<a class="nb" href="{TEL}">{S["tel"]}</a>'
    return '<div class="faq">' + ''.join(
        f'<details{" open" if i == 0 else ""}><summary><b>Q</b><span>{esc(q)}</span>{ic("down")}</summary><div><p>{esc(a).replace(S["tel"], num)}</p></div></details>'
        for i, (q, a) in enumerate(items)) + '</div>'


def head(t, sub='', tag='h2', id_=''):
    i = f' id="{id_}"' if id_ else ''
    return f'<{tag} class="h2"{i}>{t}</{tag}>' + (f'<p class="sub">{sub}</p>' if sub else '')


def wave(cls):
    return (f'<svg class="wave {cls}" viewBox="0 0 1440 90" preserveAspectRatio="none" aria-hidden="true">'
            '<path d="M0 52c120-34 240-34 360 0s240 34 360 0 240-34 360 0 240 34 360 0v38H0z" opacity=".45"/>'
            '<path d="M0 64c120 24 240 24 360 0s240-24 360 0 240 24 360 0 240-24 360 0v26H0z"/></svg>')


def cta(r=''):
    a, b, c = S['tel'].split('-')
    return f'''<section class="cta">{wave("wave-top")}
<div class="wrap cta-in">
<a class="cta-num" href="{TEL}" aria-label="전화하기 {S["tel"]}"><span>{a}</span><span>{b}</span><span>{c}</span></a>
<div class="cta-t"><h2>무슨 청소인지 모르셔도<br>편하게 전화 주세요</h2>
<p>보이는 대로 말씀해 주시면 됩니다. 통화가 어려우시면 문자나 카카오톡으로 사진을 보내 주세요.</p>
<div class="cta-b"><a class="btn btn-white" href="{TEL}">{ic("phone")}전화하기</a><a class="btn btn-white" href="{SMS}">{ic("msg")}문자 보내기</a>
<a class="btn btn-kakao" href="{S["kakao"]}" target="_blank" rel="noopener">{ic("kakao")}카카오톡 상담</a><a class="btn btn-ghost" href="{r}contact.html">{ic("note")}견적 문의</a></div>
<p class="cta-2">대표번호 <a href="{TEL2}">{S["tel2"]}</a></p></div>
</div></section>'''


# ───────── 틀
def shell(path, title, desc, body, active='', depth=0, ld=None, base=None):
    r = '../' * depth
    url = S['url'] + ('' if path == 'index.html' else path)
    nav = [('index.html', '홈'), ('about.html', '회사 소개'), (None, '청소 서비스'), ('cases.html', '현장 사례'), ('contact.html', '견적 문의')]
    li = []
    for href, t in nav:
        if href:
            cur = ' aria-current="page"' if href == active else ''
            li.append(f'<li><a href="{r}{href}"{cur}>{t}</a></li>')
        else:
            on = ' class="on"' if active.startswith('service') else ''
            li.append(f'<li class="has-sub"><button type="button" aria-expanded="false" aria-controls="submenu"{on}>{t}{ic("down")}</button><ul id="submenu">' + ''.join(
                f'<li><a href="{r}service-{s["key"]}.html"{" aria-current=page" if active == "service-" + s["key"] else ""}>{esc(s["name"])}</a></li>' for s in SERVICES) + '</ul></li>')
    inner = f'''<a class="skip" href="#main">본문 바로가기</a>
<div class="bar"><div class="wrap bar-in"><p>서울·경기·인천 종합청소업체</p>
{"".join(chan(k, t, "bar-l ") for k, t in CHAN)}</div></div>
<header class="hd"><div class="wrap hd-in">
<a class="brand" href="{r}index.html"><img src="{r}assets/img/brand/logo-192.webp" width="192" height="192" alt=""><img class="brand-w" src="{r}assets/img/brand/wordmark.svg" width="762" height="314" alt="종합청소업체 클린앵커 홈"></a>
<nav class="nav" id="nav" aria-label="주 메뉴"><ul>{"".join(li)}</ul><div class="nav-s">{"".join(chan(k, t) for k, t in CHAN[:3])}</div></nav>
<a class="hd-call" href="{TEL}">{ic("phone")}<span>{S["tel"]}</span></a>
<button type="button" class="burger" aria-expanded="false" aria-controls="nav">{ic("menu")}<span>메뉴</span></button>
</div></header>
<main id="main">
{body}
</main>
<footer class="ft"><div class="wrap">
<div class="ft-a"><img src="{r}assets/img/brand/wordmark-white.svg" width="762" height="314" alt="종합청소업체 클린앵커" loading="lazy">
<p>대표번호 <a href="{TEL2}">{S["tel2"]}</a><br>휴대전화 <a href="{TEL}">{S["tel"]}</a><br>이메일 <a href="mailto:{S["email"]}">{S["email"]}</a></p></div>
<nav class="ft-n" aria-label="아래쪽 메뉴"><ul>{"".join(f'<li><a href="{r}service-{s["key"]}.html">{esc(s["name"])}</a></li>' for s in SERVICES)}</ul>
<ul><li><a href="{r}about.html">회사 소개</a></li><li><a href="{r}cases.html">현장 사례</a></li><li><a href="{r}contact.html">견적 문의</a></li></ul>
<ul class="ft-s">{"".join(f"<li>{chan(k, t)}</li>" for k, t in CHAN)}</ul></nav>
<p class="ft-i">상호 {S["bizname"]} <i></i> 대표 {S["ceo"]} <i></i> 사업자등록번호 {S["biz"]}<br>주소 {S["addr"]} ({S["addr2"]})</p>
<p class="ft-c">© {S["name"]}. 현장 사례의 사진과 영상은 모두 클린앵커가 일한 현장에서 찍었습니다.</p>
</div></footer>
<nav class="dock" aria-label="바로 문의"><a class="dock-t" href="{TEL}" aria-label="전화하기">{ic("phone")}전화</a><a class="dock-s" href="{SMS}" aria-label="문자 보내기">{ic("msg")}문자</a><a class="dock-k" href="{S["kakao"]}" target="_blank" rel="noopener" aria-label="카카오톡 상담">{ic("kakao")}카톡</a></nav>
<div class="fab"><a class="fab-t" href="{TEL}" aria-label="전화하기 {S["tel"]}">{ic("phone")}전화</a><a class="fab-k" href="{S["kakao"]}" target="_blank" rel="noopener">{ic("kakao")}카톡</a><a class="fab-u" href="#top">{ic("up")}맨 위로</a></div>'''
    graph = [{'@context': 'https://schema.org', '@type': 'LocalBusiness', '@id': S['url'] + '#company', 'name': S['name'], 'alternateName': 'Clean Anchor',
              'description': '서울·경기·인천 종합청소업체. 외벽, 유리창, 카페트, 준공, 상업시설, 냄새제거, 특수청소.', 'url': S['url'],
              'telephone': '+82-' + S['tel'][1:], 'email': S['email'], 'image': S['url'] + 'assets/img/brand/og.jpg', 'logo': S['url'] + 'assets/img/brand/icon-512.png',
              'address': {'@type': 'PostalAddress', 'streetAddress': '동축로 70, B동 4층 B-A-04-43호', 'addressLocality': '고양시 덕양구', 'addressRegion': '경기도', 'addressCountry': 'KR'},
              'areaServed': ['서울특별시', '경기도', '인천광역시'], 'sameAs': [S[k] for k, _ in CHAN]}]
    graph += ld or []
    bs = f'\n<base href="{base}">' if base else ''
    write(path, f'''<!DOCTYPE html>
<html lang="ko" id="top">
<head>
<meta charset="utf-8">{bs}
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:locale" content="ko_KR"><meta property="og:site_name" content="{S["name"]}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{S["url"]}{ver("assets/img/brand/og.jpg")}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="theme-color" content="#01325F"><meta name="format-detection" content="telephone=no">
<link rel="icon" href="{r}assets/img/brand/favicon.svg" type="image/svg+xml"><link rel="icon" href="{r}assets/img/brand/icon-192.png" sizes="192x192"><link rel="apple-touch-icon" href="{r}assets/img/brand/apple-touch-icon.png">
<script>(function(d){{try{{var m=localStorage.caStill;if(m==='1'||(m!=='0'&&matchMedia('(prefers-reduced-motion:reduce)').matches))d.classList.add('still')}}catch(e){{}}if(innerWidth<1090)d.classList.add('nav-m')}})(document.documentElement)</script>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@500;700;900&display=swap">
<link rel="stylesheet" href="{r}{ver("assets/css/site.css")}">
<noscript><style>@media(max-width:1089px){{.hd{{position:static}}.hd-in,.nav ul{{flex-wrap:wrap}}.nav .has-sub ul{{display:flex;position:static;transform:none;width:auto;padding:0;border:0;box-shadow:none}}.nav .has-sub ul a{{width:auto}}}}.tabs,[data-motion],.film-play,.form{{display:none!important}}[data-panel][hidden]{{display:block!important}}</style></noscript>
<script src="{r}{ver("assets/js/site.js")}" defer></script>
<script type="application/ld+json">{json.dumps(graph if len(graph) > 1 else graph[0], ensure_ascii=False)}</script>
</head>
<body>
{sprite(inner)}
{inner}{SMART}
</body>
</html>
''')


def crumbs(items, r=''):
    out = [f'<li><a href="{r}index.html">홈</a></li>']
    for href, t in items:
        out.append(f'<li><a href="{r}{href}">{esc(t)}</a></li>' if href else f'<li aria-current="page">{esc(t)}</li>')
    return f'<nav class="crumb" aria-label="현재 위치"><ol>{"".join(out)}</ol></nav>'


def faq_ld(items):
    return {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in items]}


# ───────── 홈
# 첫 화면 가운데에 크게 놓는 회사 이름. 글꼴(Black Han Sans, OFL)의 윤곽이라 글꼴을 따로 받지 않는다
NAME = ('M85.8 35.7L85.8 39.8L112.5 39.8L114 1.6L12 1.6L12 16.5L85.8 16.5L85.8 20.8L12 20.8L12 35.7L85.8 35.7zM9 42.8L9 57.3L117 57.3L117 42.8L9 42.8zM114 95L114 61L12 61L12 75.9L85.8 75.9L85.8 80.1L12 80.1L12 114L115.5 114L115.5 99.1L40 99.1L40 95L114 95zM238.8 0L210.6 0L210.6 79.8L238.8 79.8L238.8 0zM133.5 26.4L133.5 71.2L200.4 71.2L200.4 51.6L161.7 51.6L161.7 46L197.4 46L197.4 1.2L133.5 1.2L133.5 20.8L169.2 20.8L169.2 26.4L133.5 26.4zM164.7 76.8L136.5 76.8L136.5 114L238.8 114L238.8 91.5L164.7 91.5L164.7 76.8z',
        'M306.6 38.2Q306.6 49.8 299.6 56.8Q292.5 63.8 280.9 63.8Q269.4 63.8 262.3 56.8Q255.3 49.8 255.3 38.2L255.3 25.5Q255.3 13.9 262.3 7Q269.4 0 280.9 0Q292.5 0 299.6 7Q306.6 13.9 306.6 25.5L306.6 38.2zM341.1 0L366.3 0L366.3 63.8L341.1 63.8L341.1 42.8L336.6 42.8L336.6 63.8L311.4 63.8L311.4 0L336.6 0L336.6 20.2L341.1 20.2L341.1 0zM278.1 38.4Q278.1 39.6 278.9 40.4Q279.8 41.2 280.9 41.2Q282.1 41.2 283 40.4Q283.8 39.6 283.8 38.4L283.8 25.3Q283.8 24.1 283 23.3Q282.1 22.5 280.9 22.5Q279.8 22.5 278.9 23.3Q278.1 24.1 278.1 25.3L278.1 38.4zM342.8 67.8Q352.9 67.8 359.6 74.3Q366.3 80.8 366.3 90.9Q366.3 101 359.6 107.5Q352.9 114 342.8 114L287.8 114Q277.6 114 271 107.5Q264.3 101 264.3 90.9Q264.3 80.8 271 74.3Q277.6 67.8 287.8 67.8L342.8 67.8zM335.2 93.8Q336.4 93.8 337.3 92.9Q338.1 92.1 338.1 90.9Q338.1 89.7 337.3 88.9Q336.4 88 335.2 88L295.3 88Q294.1 88 293.3 88.9Q292.5 89.7 292.5 90.9Q292.5 92.1 293.3 92.9Q294.1 93.8 295.3 93.8L335.2 93.8zM487.8 0L487.8 114L459.6 114L459.6 65.8L443.8 65.8L443.8 53.1Q439.9 70.6 431.6 83.3Q423.1 96 411.1 102.8Q399 109.5 384.3 109.5L381.3 87Q389.4 87 397.9 81.3Q406.3 75.6 411.9 63L384.3 63L384.3 40.5L417.6 40.5Q418.6 33.3 418.6 23.7L382.8 23.7L382.8 1.2L446.8 1.2L446.8 23.7Q446.8 34 445.5 43.4L459.6 43.4L459.6 0L487.8 0z')


def hero():
    def im(n, ws, h, sizes):
        return (f'<img src="assets/img/site/hero-{n}-{ws[0]}.webp" srcset="' + ', '.join(f'assets/img/site/hero-{n}-{w}.webp {w}w' for w in ws)
                + f'" sizes="(max-width:1080px) and (orientation:portrait) {sizes[0]}, {sizes[1]}" width="{ws[0]}" height="{h}" alt="">')
    pan = lambda c, k, t, img: f'<a class="hp hp-{c}" href="service-{k}.html">{img}<b>{t}</b></a>'
    return f'''<section class="hero"><div class="hs">
<div class="hs-t"><h1><span>서울·경기·인천 종합청소업체</span> <span class="vh">{S["name"]}</span><svg viewBox="-14 -4 510 124" aria-hidden="true"><defs><linearGradient id="hn1" x1="0" y1="0" x2="0" y2="1"><stop offset=".24" stop-color="#fff"/><stop offset=".87" stop-color="#D5ECFF"/><stop offset="1" stop-color="#BFE1FF"/></linearGradient><linearGradient id="hn2" x1="0" y1="0" x2="0" y2="1"><stop offset=".08" stop-color="#9BE1FF"/><stop offset=".92" stop-color="#2FB4FF"/></linearGradient></defs><g transform="skewX(-9)"><path fill="url(#hn1)" d="{NAME[0]}"/><path fill="url(#hn2)" d="{NAME[1]}"/></g></svg></h1>
<a class="hs-n" href="{TEL}" aria-label="전화하기 {S["tel"]}">{ic("phone")}<b>{S["tel"]}</b></a></div>
{pan("w", "wall", "외벽 청소", im("sky", (1600, 800), 800, ("60vw", "52vw")))}
{pan("l", "commercial", "상업시설 청소", im("lift", (1680, 1200, 900), 1288, ("100vw", "54vw")))}
{pan("c", "carpet", "카페트 청소", im("carpet", (1500, 1100, 800), 1146, ("94vw", "50vw")))}
{pan("g", "window", "유리창 청소", im("glass", (1990, 1400, 1000), 1057, ("118vw", "56vw")))}
<i class="hs-m"></i><span class="hs-r">{im("rope", (980, 500), 1600, ("42vw", "28vw"))}</span><picture class="hs-w"><source media="(max-width:1080px) and (orientation:portrait)" srcset="assets/img/site/hero-water-s.webp" width="300" height="375"><img src="assets/img/site/hero-water.webp" width="550" height="625" alt=""></picture></div>
<div class="wrap hero-w"><p class="hero-s">흔들림 없는 청소의 기준</p>
<p class="hero-p">외벽과 유리창, 식당 후드는 물론<br class="m"> 화재·침수 현장도 맡습니다.<br> 상담부터 마감 검수까지<br class="m"> 대표가 직접 챙깁니다.</p>
<div class="hero-b"><a class="btn btn-navy btn-l" href="{TEL}">{ic("phone")}<span>전화하기 <b>{S["tel"]}</b></span></a><a class="btn btn-line btn-l" href="contact.html">무료 견적 문의 {ic("arrow")}</a></div></div></section>'''


def home():
    cards = ''.join(
        f'<a class="svc" href="service-{s["key"]}.html">{clip(s["card"], cap=False, label=s["name"])}<strong>{esc(s["name"])}</strong><span>{esc(s["one"])}</span><em>자세히 보기 {ic("arrow")}</em></a>'
        for s in SERVICES)
    both = [c for c in CASES if first(c, '전') and first(c, '후')]
    row1 = [c for c in both if c['svc'] in ('wall', 'window', 'completion', 'carpet')]
    row2 = [c for c in both if c['svc'] in ('commercial', 'special')]

    def row(cs, cls):
        return (f'<div class="mq {cls}" style="--n:{len(cs)}"><div class="mq-t"><div class="mq-g">{"".join(case_card(c) for c in cs)}</div>'
                f'<div class="mq-g mq-d" aria-hidden="true">{"".join(case_card(c, dup=True) for c in cs)}</div></div></div>')
    tabs = ['jamsil', 'moss-wall', 'shop-window', 'floor', 'hood-outside', 'room-fire']
    regions = ''.join(f'<div><h3>{a}</h3><p>{" ".join(f"<span>{esc(t)}</span>" for t in names.split())}</p></div>' for a, names in REGIONS.items())
    body = f'''{hero()}

<section class="sec" id="services"><div class="wrap">{head("어떤 <em>청소</em>를 찾으세요?", "사진을 누르면 자세한 설명과 현장 사진이 나옵니다.")}
<div class="svcs">{cards}<div class="svc svc-q"><strong>무슨 청소인지<br>잘 모르시겠어요?</strong><span>보이는 대로 말씀해 주시면 알맞은 청소를 알려 드립니다.</span><a class="btn btn-white" href="{TEL}">{ic("phone")}전화로 물어보기</a></div></div>
<p class="center">{motion_btn()}</p></div></section>

<section class="strip" aria-label="클린앵커 한눈에 보기"><div class="wrap"><dl><div><dt>청소 분야</dt><dd><b>{len(SERVICES)}</b>가지</dd></div><div><dt>사진으로 보여 드리는 현장</dt><dd><b>{len(CASES)}</b>곳</dd></div><div><dt>찾아가는 지역</dt><dd class="s">서울·경기·인천</dd></div></dl></div></section>

<section class="sec sky" id="compare"><div class="wrap">{head("청소 <em>전후</em>를 비교해 보세요", "가운데 손잡이를 좌우로 밀어 보세요.")}
<div class="tabs" data-tabs role="group" aria-label="비교할 현장 고르기">{"".join(f'<button type="button" aria-pressed="{"true" if i == 0 else "false"}" data-tab="{k}">{esc(COMPARE[k][0])}</button>' for i, k in enumerate(tabs))}</div>
<div class="cmp-s">{"".join(f'<div data-panel="{k}"{"" if i == 0 else " hidden"}>{compare(k)}</div>' for i, k in enumerate(tabs))}</div></div></section>

<section class="sec" id="films"><div class="wrap">{head("영상으로 보는 <em>작업 현장</em>", "버튼을 누르면 영상이 나옵니다. 소리는 나지 않습니다.")}
{film_box(["jamsil", "yangju", "wangsimni", "guro", "incheon"])}
<p class="center"><a class="btn btn-line" href="{S["youtube"]}" target="_blank" rel="noopener">{ic("youtube")}유튜브에서 더 보기</a></p></div></section>

<section class="sec sky flow" id="cases"><div class="wrap">{head("클린앵커가 다녀간 <em>현장</em>", "사진을 누르면 처음부터 마무리까지 순서대로 나옵니다.")}</div>
{row(row1, "")}{row(row2, "mq-r")}
<p class="center wrap"><a class="btn btn-navy" href="cases.html">현장 {len(CASES)}곳 모두 보기 {ic("arrow")}</a>{motion_btn()}</p></section>

<section class="sec" id="ceo"><div class="wrap">{ceo_block()}</div></section>

<section class="sec sky" id="worry"><div class="wrap">{head('청소 맡길 때<br class="m"> <em class="red">이런 걱정</em> 있으셨지요?', "클린앵커는 이렇게 합니다.")}
<ul class="worry">{"".join(f'<li><p class="wq">{ic("shield")}<span>{q}</span></p><div><strong>{esc(a)}</strong><p>{esc(t)}</p></div></li>' for q, a, t in WORRIES)}</ul>
<ul class="hows">{"".join(f'<li><figure>{pic(k, t, sizes="(max-width:700px) 46vw, 17rem")}<figcaption><strong>{esc(t)}</strong><span>{esc(d)}</span></figcaption></figure></li>' for k, t, d in HOWWEWORK)}</ul></div></section>

<section class="sec" id="steps"><div class="wrap">{head("전화부터 마무리까지 <em>다섯 단계</em>", "순서대로 안내해 드립니다.")}{chain([(None, t, d) for t, d in STEPS])}</div></section>

<section class="sec sky" id="faq"><div class="wrap">{head("자주 묻는 <em>질문</em>")}{faq_list(FAQ)}</div></section>

<section class="sec" id="regions"><div class="wrap">{head("이 지역에서 <em>작업했습니다</em>", "여기에 없는 동네도 전화로 물어보세요.")}<div class="regions">{regions}</div></div></section>
{cta()}'''
    shell('index.html', '클린앵커 | 서울·경기·인천 종합청소업체',
          f'외벽, 유리창, 식당 후드, 준공청소는 물론 화재·침수·유품정리도 맡습니다. 상담부터 마감 검수까지 대표가 직접 챙깁니다. 상담 {S["tel"]}',
          body, 'index.html', ld=[faq_ld(FAQ)])


def ceo_block(r=''):
    return f'''<div class="ceo"><figure><img src="{r}assets/img/site/ceo.webp" width="736" height="856" alt="클린앵커 대표 {S["ceo"]}" loading="lazy"><figcaption>클린앵커 대표 <strong>{S["ceo"]}</strong></figcaption></figure>
<div class="ceo-t"><h2>안녕하세요,<br>클린앵커 대표 <em>{S["ceo"]}</em>입니다.</h2>
<p>맡은 일은 제대로, 끝까지 합니다.</p><p>상담도 현장 관리도 마감 검수도 제가 직접 챙깁니다.</p>
<p class="ceo-s">우리는 프로의 자세로 일합니다.</p></div></div>'''


def chain(items, r=''):
    """닻줄로 이어진 순서"""
    out = []
    for i, (k, t, d) in enumerate(items, 1):
        im = f'<span class="st-p">{pic(k, t, r, "(max-width:700px) 80vw, 20rem")}</span>' if k else ''
        out.append(f'<li{" class=has-p" if k else ""}><b class="st-n">{i}<span class="vh">단계</span></b><div class="st-c"><div><h3>{esc(t)}</h3><p>{esc(d)}</p></div>{im}</div></li>')
    return f'<ol class="chain">{"".join(out)}</ol><img class="chain-a" src="{r}assets/img/brand/anchor.svg" width="500" height="610" alt="" loading="lazy">'


# ───────── 서비스
def service(s):
    cs = [c for c in CASES if c['svc'] == s['key']]
    rest = [k for k in s['clips'] if k != s['card']]
    has_film = bool(s['films'])
    jump = [('clips', '작업 영상')] if rest or has_film else []
    if s['compare']:
        jump.append(('compare', '전·후 비교'))
    jump += [('cases', '현장 사례'), ('steps', '청소 순서'), ('scope', '해 드리는 일'), ('faq', '묻고 답하기')]
    tone = ['', ' sky']
    n = [0]

    def sec(id_, inner):
        n[0] += 1
        return f'<section class="sec{tone[n[0] % 2]}" id="{id_}"><div class="wrap">{inner}</div></section>'
    tags = f'<div class="made"><h3>{esc(s["tags"][0])}</h3><p>{"".join(f"<span>{esc(t)}</span>" for t in s["tags"][1])}</p></div>' if s['tags'] else ''
    lead = '<br>'.join(esc(x) for x in s['lead'].split('\n'))
    parts = [f'''<section class="top"><div class="wrap">{crumbs([(None, s["name"])])}
<div class="top-in"><div class="top-t"><h1>{esc(s["title"])}</h1><p>{lead}</p>
<div class="hero-b"><a class="btn btn-navy btn-l" href="{TEL}">{ic("phone")}<span>전화하기 <b>{S["tel"]}</b></span></a><a class="btn btn-line btn-l" href="contact.html?s={s["key"]}">무료 견적 문의 {ic("arrow")}</a></div></div>
<div class="top-c">{clip(s["card"])}</div></div>
<nav class="jump" aria-label="이 페이지에서 바로 찾기"><b>바로 찾기</b>{"".join(f'<a href="#{i}">{t}</a>' for i, t in jump)}</nav></div></section>''',
             sec('checks', head('이럴 때 <em>부르세요</em>') + f'<ul class="checks">{"".join(f"<li>{CK}<span>{esc(c)}</span></li>" for c in s["checks"])}</ul>{tags}')]
    if rest or has_film:
        g = f'<div class="clips">{"".join(clip(k) for k in rest)}</div><p class="center">{motion_btn()}</p>' if rest else ''
        f = f'<h3 class="h3">눌러서 보는 영상</h3>{films_block(s["films"])}' if has_film else ''
        parts.append(sec('clips', head('실제로 <em>이렇게</em> 작업합니다', '클린앵커가 직접 찍은 작업 영상입니다. 소리는 나지 않습니다.') + g + f))
    if s['compare']:
        parts.append(sec('compare', head('청소 <em>전후</em>를 비교해 보세요', '가운데 손잡이를 좌우로 밀어 보세요.') + f'<div class="cmps">{"".join(compare(k) for k in s["compare"])}</div>'))
    more = f'<p class="center"><a class="btn btn-navy" href="cases.html#{s["key"]}">사례 {len(cs)}곳 모두 보기 {ic("arrow")}</a></p>' if len(cs) > 6 else ''
    parts.append(sec('cases', head(f'{esc(s["name"])} <em>현장 사례</em>', '사진을 누르면 처음부터 마무리까지 순서대로 나옵니다.') + f'<div class="cases{" cases-2" if len(cs) == 2 else ""}">{"".join(case_card(c) for c in cs[:6])}</div>{more}'))
    parts.append(sec('steps', head('청소는 <em>이 순서</em>로 합니다') + chain(s['steps'])))
    note = f'<p class="note note-r"><strong>꼭 지켜 주세요</strong>{esc(s["notice"])}</p>' if s.get('notice') else ''
    parts.append(sec('scope', head('어디까지 <em>해 주시나요?</em>') + f'''<div class="scope">
<div class="sc-in"><h3>기본으로 해 드립니다</h3><ul>{"".join(f"<li>{CK}{esc(x)}</li>" for x in s["include"])}</ul></div>
<div class="sc-op"><h3>따로 말씀해 주세요</h3><ul>{"".join(f"<li>{PL}{esc(x)}</li>" for x in s["option"])}</ul></div>
<div class="sc-te"><h3>상담할 때 알려 주세요</h3><ul>{"".join(f"<li>{CK}{esc(x)}</li>" for x in s["tell"])}</ul></div></div>
{note}<p class="note"><strong>이런 것은 어렵습니다</strong>{esc(s["limit"])}</p>'''))
    parts.append(sec('faq', head('자주 묻는 <em>질문</em>') + faq_list(s['faq'])))
    others = ''.join(f'<a class="oth" href="service-{o["key"]}.html">{pic(o["hero"], "", sizes="9rem")}<strong>{esc(o["name"])}</strong></a>' for o in SERVICES if o is not s)
    parts.append(sec('others', head('다른 청소도 <em>함께</em> 맡기세요') + f'<div class="oths">{others}</div>'))
    ld = [{'@context': 'https://schema.org', '@type': 'Service', 'name': s['title'], 'description': s['one'], 'provider': {'@id': S['url'] + '#company'}, 'areaServed': ['서울특별시', '경기도', '인천광역시']}, faq_ld(s['faq'])]
    shell(f'service-{s["key"]}.html', f'{s["title"]} | 클린앵커', f'{s["one"]} 서울·경기·인천 {s["name"]} 전후 사진과 작업 영상, 청소 순서를 담았습니다. 상담 {S["tel"]}',
          '\n'.join(parts) + cta(), 'service-' + s['key'], ld=ld)


# ───────── 현장 사례
def cases_index():
    n = {s['key']: sum(c['svc'] == s['key'] for c in CASES) for s in SERVICES}
    fil = f'<button type="button" data-f="" aria-pressed="true">전체 <b>{len(CASES)}</b></button>' + ''.join(
        f'<button type="button" data-f="{s["key"]}" aria-pressed="false">{esc(SHORT[s["key"]])} <b>{n[s["key"]]}</b></button>' for s in SERVICES)
    # 서비스가 골고루 섞이도록 한 곳씩 번갈아 놓는다
    lanes = [[c for c in CASES if c['svc'] == s['key']] for s in SERVICES]
    mixed = [lane[i] for i in range(max(map(len, lanes))) for lane in lanes if i < len(lane)]
    body = f'''<section class="top top-s"><div class="wrap">{crumbs([(None, "현장 사례")])}<h1>현장 사례 <em>{len(CASES)}곳</em></h1><p>모두 클린앵커가 직접 일하고 찍은 사진입니다. 보고 싶은 청소를 골라 주세요.</p></div></section>
<section class="sec"><div class="wrap"><div class="tabs tabs-f" data-filter role="group" aria-label="청소 종류 고르기">{fil}</div>
<p class="count" aria-live="polite" data-count></p>
<div class="cases" data-cases>{"".join(case_card(c) for c in mixed)}</div>
<p class="center"><button type="button" class="btn btn-navy btn-l" data-more hidden>사례 더 보기</button></p></div></section>{cta()}'''
    shell('cases.html', '현장 사례 | 클린앵커', f'클린앵커가 작업한 현장 {len(CASES)}곳의 전·중·후 사진입니다. 외벽, 유리창, 식당 후드, 준공, 냄새제거, 화재, 유품정리 사례를 종류별로 모았습니다.', body, 'cases.html')


def case_page(c):
    r = '../'
    s = SVC[c['svc']]
    same = [x for x in CASES if x['svc'] == c['svc']]
    i = same.index(c)
    nx = same[(i + 1) % len(same)]
    others = [same[(i + k) % len(same)] for k in range(1, min(4, len(same)))]
    cmps = [k for k, v in COMPARE.items() if v[2] == c['id']]
    names = {'전': ('작업 전', 'a'), '중': ('작업하는 모습', 'c'), '후': ('작업 후', 'b')}
    secs = ''
    for ph in '전중후':
        ps = [x for x in c['photos'] if x[0] == ph]
        cl = c['clips'] if ph == '중' else []
        if not ps and not cl:
            continue
        figs = ''.join(clip(k, r) for k in cl)
        for _, no, cap in ps:
            key = f'{c["code"]}-{no}'
            w, h = webp_size(f'assets/img/case/{key}.webp')
            figs += f'<figure style="--ar:{w / h:.3f}"><a href="{r}assets/img/case/{key}.webp">{pic(key, cap, r)}</a><figcaption>{esc(cap)}</figcaption></figure>'
        nm, t = names[ph]
        secs += f'<section class="phase"><h2><b class="tag tag-{t}">{ph}</b>{nm}</h2><div class="ph">{figs}</div></section>'
    cm = f'<section class="phase"><h2>손잡이를 밀어 비교해 보세요</h2><div class="cmps">{"".join(compare(k, r, link=False) for k in cmps)}</div></section>' if cmps else ''
    fi = f'<section class="phase"><h2>영상으로 보기</h2>{films_block([c["film"]], r)}</section>' if c['film'] else ''
    priv = '<p class="note">사는 분의 사정을 생각해 지역은 시·구까지만 적었습니다.</p>' if c['svc'] == 'special' and any(k in c['id'] for k in ('belongings', 'clear', 'fire')) else ''
    body = f'''<section class="top top-s"><div class="wrap">{crumbs([("cases.html", "현장 사례"), (None, c["title"])], r)}<p class="top-k">{esc(c["region"])} · <a href="{r}service-{s["key"]}.html">{esc(s["name"])}</a></p><h1>{esc(c["title"])}</h1><p>{esc(c["summary"])}</p></div></section>
<div class="sec"><div class="wrap one">{cm}{secs}{fi}{priv}
<p class="hint">사진을 누르면 크게 나옵니다.<br class="m"> 돌아올 때는 뒤로 가기를 누르세요.</p>
<div class="pn"><a class="btn btn-line" href="{r}cases.html#{s["key"]}">{esc(s["name"])} 사례 목록</a><a class="btn btn-navy" href="{nx["id"]}.html">다음 현장 보기 {ic("arrow")}</a></div></div></div>
<section class="sec sky"><div class="wrap">{head(f"비슷한 <em class='w'>{esc(s['name'])}</em> 현장")}<div class="cases">{"".join(case_card(x, r) for x in others)}</div></div></section>{cta(r)}'''
    shell(f'cases/{c["id"]}.html', f'{c["region"]} {c["title"]} | 클린앵커', f'{c["summary"]} 작업 전·중·후 사진 {len(c["photos"])}장.', body, 'cases.html', depth=1)


# ───────── 회사 소개
def about():
    q = S['addr'].split(',')[0]
    body = f'''<section class="top"><div class="wrap">{crumbs([(None, "회사 소개")])}
<div class="top-in top-a"><div class="top-t"><h1>닻처럼 <em>흔들림 없는</em> 청소</h1><p>배는 닻을 내리면 거센 물결에도 떠내려가지 않습니다. 소중한 공간을 닻처럼 든든히 지키겠다는 마음으로 클린앵커(Clean Anchor)라는 이름을 지었습니다.</p></div>
<div class="top-l"><img src="assets/img/brand/logo-512.webp" width="512" height="512" alt="클린앵커 로고: 동그란 테두리 안의 남색 닻"></div></div></div></section>
<section class="sec"><div class="wrap">{ceo_block()}</div></section>
<section class="sec sky"><div class="wrap">{head("이름을 걸고 <em>찾아갑니다</em>", "차에도, 모자와 조끼에도 클린앵커 이름을 달았습니다.")}
<div class="duo-p"><figure><img src="assets/img/site/van.webp" width="{webp_size("assets/img/site/van.webp")[0]}" height="{webp_size("assets/img/site/van.webp")[1]}" alt="클린앵커 이름과 대표번호가 붙은 작업 차량" loading="lazy"><figcaption>현장에 도착한 클린앵커 차량</figcaption></figure>
<figure>{pic("n04-5", "닻을 새긴 모자와 클린앵커 조끼 차림으로 소독하는 모습", sizes="(max-width:700px) 92vw, 22rem")}<figcaption>닻 모자와 클린앵커 조끼</figcaption></figure></div></div></section>
<section class="sec"><div class="wrap">{head("현장에 맞는 <em>장비</em>를 씁니다", "모두 저희가 일하면서 찍은 사진입니다.")}<ul class="gear">{"".join(f'<li><figure>{pic(k, t, sizes="(max-width:700px) 46vw, 17rem")}<figcaption><strong>{esc(t)}</strong><span>{esc(d)}</span></figcaption></figure></li>' for k, t, d in GEAR)}</ul></div></section>
<section class="sec sky" id="info"><div class="wrap">{head("회사 <em>정보</em>")}
<dl class="info"><div><dt>상호</dt><dd>{S["bizname"]}</dd></div><div><dt>대표</dt><dd>{S["ceo"]}</dd></div><div><dt>사업자등록번호</dt><dd>{S["biz"]}</dd></div>
<div><dt>대표번호</dt><dd><a href="{TEL2}">{S["tel2"]}</a></dd></div><div><dt>휴대전화</dt><dd><a href="{TEL}">{S["tel"]}</a></dd></div><div><dt>이메일</dt><dd><a href="mailto:{S["email"]}">{S["email"]}</a></dd></div>
<div class="wide"><dt>주소</dt><dd>{S["addr"]}<br>({S["addr2"]})<span class="maps"><a class="btn btn-s btn-line" href="https://map.naver.com/p/search/{q}" target="_blank" rel="noopener">{ic("pin")}네이버 지도로 보기</a><a class="btn btn-s btn-line" href="https://map.kakao.com/link/search/{q}" target="_blank" rel="noopener">{ic("pin")}카카오맵으로 보기</a></span></dd></div></dl></div></section>{cta()}'''
    shell('about.html', '회사 소개 | 클린앵커', f'닻처럼 흔들림 없이 청소합니다. 상담부터 현장 관리, 마감 검수까지 {S["ceo"]} 대표가 직접 챙깁니다. 회사 정보와 장비 사진을 실었습니다.', body, 'about.html')


# ───────── 견적 문의
def contact():
    a, b, c = S['tel'].split('-')

    def chips(name, items, typ='checkbox'):
        return '<div class="chips">' + ''.join(f'<label><input type="{typ}" name="{name}" value="{esc(v)}"{f" data-k={k}" if k else ""}><span>{esc(v)}</span></label>' for k, v in items) + '</div>'
    svc = chips('svc', [(s['key'], s['name']) for s in SERVICES] + [('', '잘 모르겠어요')])
    place = chips('place', [('', x) for x in ('집', '가게·식당', '사무실', '건물 전체', '공장·창고', '그 밖의 곳')], 'radio')
    when = chips('when', [('', x) for x in ('되도록 빨리', '이번 달 안에', '급하지 않아요', '아직 모르겠어요')], 'radio')
    body = f'''<section class="top top-s"><div class="wrap">{crumbs([(None, "견적 문의")])}<h1>무료 견적 <em>문의</em></h1><p>전화가 가장 빠릅니다. 통화가 어려우시면 문자나 카카오톡으로 사진을 보내 주세요.</p></div></section>
<section class="sec"><div class="wrap con">
<div class="con-l"><a class="con-n" href="{TEL}" aria-label="전화하기 {S["tel"]}"><span>{a}</span><span>{b}</span><span>{c}</span></a>
<div class="con-b"><a class="btn btn-navy btn-l" href="{TEL}">{ic("phone")}전화하기</a><a class="btn btn-blue btn-l" href="{SMS}">{ic("msg")}문자 보내기</a><a class="btn btn-kakao btn-l" href="{S["kakao"]}" target="_blank" rel="noopener">{ic("kakao")}카카오톡 상담</a><a class="btn btn-line btn-l" href="mailto:{S["email"]}">{ic("mail")}이메일 보내기</a></div>
<dl class="con-i"><div><dt>대표번호</dt><dd><a href="{TEL2}">{S["tel2"]}</a></dd></div><div><dt>이메일</dt><dd><a href="mailto:{S["email"]}">{S["email"]}</a></dd></div></dl>
<div class="con-p"><h2>사진은 이렇게 찍어 주세요</h2><ol><li>멀리서 전체가 나오게 한 장</li><li>더러운 곳을 가까이서 두세 장</li><li>창문이나 벽은 건물 바깥에서 한 장</li></ol></div></div>
<form class="form" data-form novalidate><h2>견적 신청서</h2><p class="form-p">해당하는 것을 누르시면 보낼 글을 대신 써 드립니다.</p>
<fieldset><legend>1. 어떤 청소를 맡기시겠어요? <i>여러 개 고르셔도 됩니다</i></legend>{svc}<p class="err" data-err="svc" hidden>어떤 청소인지 골라 주세요. 모르시면 <span class="nb">‘잘 모르겠어요’를</span> 누르세요.</p></fieldset>
<fieldset><legend>2. 어떤 곳을 청소할까요?</legend>{place}</fieldset>
<div class="fld"><label for="f-area">3. 어느 동네인가요?</label><input id="f-area" name="area" type="text" autocomplete="off" placeholder="예) 서울 강서구 화곡동"><p class="err" data-err="area" hidden>지역을 적어 주세요. 동네 이름만 적으셔도 됩니다.</p></div>
<fieldset><legend>4. 언제가 좋으세요?</legend>{when}</fieldset>
<div class="fld"><label for="f-memo">5. 더 하실 말씀 <i>적지 않으셔도 됩니다</i></label><textarea id="f-memo" name="memo" rows="4" placeholder="예) 2층 건물이고 앞쪽 벽에 검은 얼룩이 있어요"></textarea></div>
<div class="fld2"><div class="fld"><label for="f-name">6. 성함</label><input id="f-name" name="name" type="text" autocomplete="name" placeholder="예) 홍길동"></div>
<div class="fld"><label for="f-tel">7. 연락처</label><input id="f-tel" name="tel" type="tel" inputmode="tel" autocomplete="tel" placeholder="예) 010-1234-5678"><p class="err" data-err="tel" hidden>전화번호를 다시 확인해 주세요. 숫자로 9~11자리입니다.</p></div></div>
<button type="submit" class="btn btn-navy btn-l btn-w">보낼 글 만들기</button>
<p class="form-n">적으신 내용은 이 홈페이지에 남지 않습니다.</p>
<div class="out" data-out hidden tabindex="-1"><h3>이 글을 보내 주세요</h3><pre data-text></pre>
<div class="out-b"><a class="btn btn-blue btn-l" data-sms href="{SMS}">{ic("msg")}문자로 보내기</a><button type="button" class="btn btn-line btn-l" data-copy>{ic("copy")}<span>글 복사하기</span></button><a class="btn btn-kakao btn-l" data-kakao href="{S["kakao"]}" target="_blank" rel="noopener">{ic("kakao")}복사하고 카톡 열기</a><a class="btn btn-line btn-l" data-mail href="mailto:{S["email"]}">{ic("mail")}이메일로 보내기</a></div>
<p class="form-n" data-tip></p></div></form></div></section>
<section class="sec sky"><div class="wrap">{head("견적은 <em>이렇게</em> 정합니다")}<ul class="cost">{"".join(f"<li><strong>{esc(t)}</strong><span>{esc(d)}</span></li>" for t, d in COST)}</ul>
<p class="note"><strong>비용이 달라질 때도 있습니다</strong>처음 말씀하신 것보다 공간이나 간판이 더 있거나, 버릴 짐이 많거나, 스카이차를 불러야 할 때입니다. 그럴 때는 작업하기 전에 말씀드리고, 동의하셔야 시작합니다.</p></div></section>
<section class="sec"><div class="wrap">{head("자주 묻는 <em>질문</em>")}{faq_list(FAQ)}</div></section>'''
    shell('contact.html', '견적 문의 | 클린앵커', f'클린앵커 무료 견적 문의. 전화·문자 {S["tel"]}, 대표번호 {S["tel2"]}, 카카오톡 채널. 사진을 보내 주시면 상담해 드립니다.', body, 'contact.html')


def notfound():
    body = f'''<section class="top top-s nf"><div class="wrap"><h1>찾으시는 페이지가 없습니다</h1><p>주소가 바뀌었거나 잘못 적힌 것 같습니다. 아래에서 다시 골라 주세요.</p>
<div class="hero-b"><a class="btn btn-navy btn-l" href="index.html">홈으로 가기</a><a class="btn btn-line btn-l" href="cases.html">현장 사례 보기</a><a class="btn btn-line btn-l" href="{TEL}">{ic("phone")}전화하기</a></div></div></section>'''
    shell('404.html', '찾으시는 페이지가 없습니다 | 클린앵커', '주소가 바뀌었거나 잘못 적힌 것 같습니다.', body, base=urlsplit(S['url']).path)


def moved(path, to, title):
    """옛 홈페이지의 주소로 들어온 사람을 새 주소로 보낸다.

    광고를 누르고 온 표시(주소의 ? 뒤)를 함께 넘기고, 새 쪽에서 처음 들어온 사람으로 세도록 거쳐 온 주소는 남기지 않는다
    """
    page, _, spot = to.partition('#')
    go = f'"{page}"+location.search' + (f'+"#{spot}"' if spot else '')
    write(path, f'''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} | 클린앵커</title>
<link rel="canonical" href="{S["url"]}{to.replace("index.html", "")}"><meta name="referrer" content="no-referrer">
<script>location.replace({go})</script><noscript><meta http-equiv="refresh" content="0;url={to}"></noscript></head>
<body style="font:700 1.25rem/1.6 sans-serif;padding:2rem"><a href="{to}">{title} 보러 가기</a></body></html>
''')


# ───────── 검사
def check(pages):
    bad = []
    ids = {}
    for rel in pages:
        with open(p(rel), encoding='utf-8') as f:
            ids[rel] = f.read()
    for rel, t in ids.items():
        if rel == '404.html':
            continue
        here = os.path.dirname(rel)
        refs = re.findall(r'(?:href|src|data-src|poster)="([^"]+)"', t)
        for ss in re.findall(r'srcset="([^"]+)"', t):
            refs += [x.split()[0] for x in ss.split(',')]
        for u in refs:
            if re.match(r'(https?:|tel:|sms:|mailto:|#i-)', u):
                continue
            u, _, frag = u.partition('#')
            u = u.split('?')[0]
            tgt = os.path.normpath(os.path.join(here, u)).replace('\\', '/') if u else rel
            if 'data-src="' + u + '"' in t and '/film/' in u:      # 영상 목록은 확장자 없이 적혀 있다
                tgt += '.mp4'
            if not os.path.exists(p(tgt)):
                bad.append(f'{rel}: 없는 파일 {u}')
            elif frag and tgt in ids and tgt != 'cases.html' and f'id="{frag}"' not in ids[tgt]:
                bad.append(f'{rel}: 없는 위치 {u}#{frag}')
    return bad


def main():
    cdir = p('cases')
    keep = {c['id'] + '.html' for c in CASES}
    if os.path.isdir(cdir):
        for f in os.listdir(cdir):
            if f.endswith('.html') and f not in keep:
                print('사례 목록에 없는 쪽이 남아 있습니다:', f)
    home()
    for s in SERVICES:
        service(s)
    cases_index()
    for c in CASES:
        case_page(c)
    about()
    contact()
    notfound()
    pages = ['index.html', 'about.html', 'cases.html', 'contact.html'] + [f'service-{s["key"]}.html' for s in SERVICES] + [f'cases/{c["id"]}.html' for c in CASES]
    write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(
        f'<url><loc>{S["url"]}{"" if x == "index.html" else x}</loc></url>\n' for x in pages) + '</urlset>\n')
    # 깃허브는 이 파일에 적힌 도메인으로 홈페이지를 연다
    write('CNAME', urlsplit(S['url']).hostname + '\n')
    moved('services.html', 'index.html#services', '청소 서비스')
    moved('portfolio.html', 'cases.html', '현장 사례')
    write('robots.txt', f'User-agent: *\nAllow: /\n\nSitemap: {S["url"]}sitemap.xml\n')
    bad = check(pages + ['404.html', 'services.html', 'portfolio.html'])
    print(f'{len(pages) + 1}쪽을 만들었습니다. 현장 {len(CASES)}곳, 사진 {sum(len(c["photos"]) for c in CASES)}장.')
    if bad:
        print('고칠 것:', *bad, sep='\n  ')
        sys.exit(1)
    print('빠진 파일과 끊긴 링크가 없습니다.')


if __name__ == '__main__':
    main()
