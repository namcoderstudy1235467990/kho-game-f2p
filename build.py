#!/usr/bin/env python3
"""Tạo lại trang chủ, sơ đồ trang và thẻ tìm kiếm cho từng game từ games.json.
Chạy: python3 build.py  (sau mỗi lần thêm/sửa game)"""
import datetime
import html
import json
import os
import re

SITE = 'https://khogamef2p.pages.dev'
NAME = 'Kho Game F2P'
ROOT = os.path.dirname(os.path.abspath(__file__))
TODAY = datetime.date.today().isoformat()
games = json.load(open(os.path.join(ROOT, 'games.json'), encoding='utf-8'))
E = html.escape


def absu(u):
    return u if u.startswith('http') else SITE + '/' + u.lstrip('/')


# ---------- thẻ SEO cho từng game ----------
for g in games:
    if g['url'].startswith('http'):
        continue
    p = os.path.join(ROOT, g['url'], 'index.html')
    if not os.path.exists(p):
        continue
    s = open(p, encoding='utf-8').read()
    title = f"{g['title']} — {g['genre'].replace(' · ', ', ')} chơi miễn phí | {NAME}"
    desc = g['about'][:300]
    ld = {
        '@context': 'https://schema.org', '@type': 'VideoGame', 'name': g['title'], 'url': absu(g['url']),
        'description': g['about'], 'genre': g['genre_en'], 'inLanguage': 'vi', 'gamePlatform': 'Web browser',
        'applicationCategory': 'Game', 'operatingSystem': 'Any', 'isAccessibleForFree': True,
        'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'VND'},
        'author': {'@type': 'Person', 'name': 'Phạm Vũ Hoài Nam'},
        'publisher': {'@type': 'Organization', 'name': NAME, 'url': SITE + '/'},
    }
    if g.get('cover'):
        ld['image'] = absu(g['cover'])
    block = '\n'.join([
        '<!--SEO-->',
        f'<meta name="description" content="{E(desc)}">',
        f'<meta name="keywords" content="{E(g["keywords"])}, kho game, game online miễn phí">',
        f'<link rel="canonical" href="{absu(g["url"])}">',
        f'<meta property="og:type" content="website"><meta property="og:site_name" content="{NAME}">',
        f'<meta property="og:title" content="{E(g["title"])} — chơi miễn phí trên trình duyệt">',
        f'<meta property="og:description" content="{E(desc)}">',
        f'<meta property="og:url" content="{absu(g["url"])}">',
        (f'<meta property="og:image" content="{absu(g["cover"])}"><meta name="twitter:card" content="summary_large_image">' if g.get('cover') else ''),
        '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>',
        '<!--/SEO-->'])
    s = re.sub(r'<!--SEO-->.*?<!--/SEO-->\n?', '', s, flags=re.S)
    s = re.sub(r'<title>.*?</title>', f'<title>{E(title)}</title>', s, count=1, flags=re.S)
    s = re.sub(r'<meta name="description"[^>]*>\n?', '', s)
    s = s.replace('</title>', '</title>\n' + block, 1)
    nos = (f'<noscript><div style="color:#dfe6f5;font:16px system-ui;max-width:640px;margin:40px auto;padding:0 20px">'
           f'<h1>{E(g["title"])}</h1><p>{E(g["about"])}</p><p>Hãy bật JavaScript để chơi. '
           f'<a style="color:#ffe08a" href="{SITE}/">Xem thêm game tại {NAME}</a></p></div></noscript>')
    s = re.sub(r'<noscript>.*?</noscript>\n?', '', s, flags=re.S)
    s = s.replace('<body>', '<body>\n' + nos, 1)
    open(p, 'w', encoding='utf-8').write(s)

# ---------- trang giới thiệu từng game (nhiều chữ để Google đọc được) ----------
INTRO_CSS = ('article{max-width:780px;margin:0 auto;padding:36px 20px 60px;line-height:1.7;color:#cfd6ea;position:relative}'
             'article h1{font-size:clamp(30px,5vw,46px)}article h2{color:#ffe08a;font-size:20px;margin-top:30px}'
             'article a{color:#8fc3ff}article .hero{width:100%;border-radius:14px;border:1px solid var(--line);display:block;margin:18px 0;image-rendering:pixelated}'
             'article .tag{margin-top:10px}article .play{display:inline-block;text-decoration:none;color:#2a1d05;font-size:16px;padding:12px 28px}'
             'article ul{padding-left:22px}article li{margin:4px 0}.more{display:flex;flex-wrap:wrap;gap:10px;padding:0;list-style:none}'
             '.more a{display:inline-block;border:1px solid var(--line);border-radius:999px;padding:6px 14px;text-decoration:none}')


def intro_href(g):
    return g['url'] + 'gioi-thieu'


for g in games:
    if g['url'].startswith('http') or not g.get('highlights'):
        continue
    url = absu(intro_href(g))
    play = absu(g['url'])
    title = f"{g['title']} — giới thiệu, cách chơi và chơi miễn phí | {NAME}"
    desc = g['about'][:300]
    others = [o for o in games if o is not g]
    ld = [
        {'@context': 'https://schema.org', '@type': 'VideoGame', 'name': g['title'], 'url': play,
         'description': g['about'], 'genre': g['genre_en'], 'inLanguage': 'vi', 'gamePlatform': 'Web browser',
         'isAccessibleForFree': True, 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'VND'},
         'author': {'@type': 'Person', 'name': 'Phạm Vũ Hoài Nam'}, 'image': absu(g['cover']) if g.get('cover') else None},
        {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': NAME, 'item': SITE + '/'},
            {'@type': 'ListItem', 'position': 2, 'name': g['title'], 'item': url}]},
    ]
    if ld[0]['image'] is None:
        del ld[0]['image']
    hl = ''.join(f'<li>{E(h)}</li>' for h in g['highlights'])
    more = ''.join(f'<li><a href="{E(absu(intro_href(o)) if (not o["url"].startswith("http") and o.get("highlights")) else o["url"])}">{E(o["title"])}</a></li>' for o in others)
    cover = (f'<img class="hero" src="{E(absu(g["cover"]))}" alt="Hình ảnh trong game {E(g["title"])}" width="800" height="450">'
             if g.get('cover') else '')
    credit = (f'<p>Nguồn hình ảnh và âm thanh: {E(g["credit"].split(" — ")[0])}.'
              + (f' <a href="credits">Xem ghi công đầy đủ</a>.' if os.path.exists(os.path.join(ROOT, g['url'], 'credits.html')) else '')
              + '</p>') if g.get('credit') else ''
    page = f'''<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article"><meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{E(g['title'])} — game {E(g['genre'].lower())} miễn phí">
<meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{url}">
{f'<meta property="og:image" content="{absu(g["cover"])}"><meta name="twitter:card" content="summary_large_image">' if g.get('cover') else ''}
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-1132142690787198" crossorigin="anonymous"></script>
<meta name="google-adsense-account" content="ca-pub-1132142690787198">
<script src="../../ads.js" async></script>
<link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;600;700&family=Playfair+Display:ital,wght@0,700;1,500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../../templates/style.css"><style>{INTRO_CSS}</style>
</head><body><article>
<p><a href="{SITE}/">‹ {NAME}</a> / {E(g['title'])}</p>
<h1>{E(g['title'])}</h1>
<div class="tag">{E(g['genre'])} · Miễn phí · Không cần tải</div>
{cover}
<p>{E(g['about'])}</p>
<p><a class="play" href="{play}">▶ Chơi {E(g['title'])} ngay</a></p>
<h2>Điểm nổi bật</h2><ul>{hl}</ul>
<h2>Cách chơi {E(g['title'])}</h2><p>{E(g['howto'])}</p>
<p><b>Điều khiển:</b> {E(g.get('controls', ''))}</p>
<h2>Câu hỏi thường gặp</h2>
<p><b>{E(g['title'])} có mất tiền không?</b> Không. Game hoàn toàn miễn phí, không cần tài khoản.</p>
<p><b>Có cần tải về hay cài đặt không?</b> Không. Bấm “Chơi ngay” là game chạy trực tiếp trên trình duyệt của máy tính hoặc điện thoại.</p>
<p><b>Game dành cho ai?</b> {E(g['who'])}</p>
<div class="ad-slot" aria-label="Quảng cáo"></div>
<h2>Game khác trong {NAME}</h2><ul class="more">{more}</ul>
{credit}
<p><a class="play" href="{play}">▶ Vào chơi {E(g['title'])}</a></p>
</article></body></html>
'''
    open(os.path.join(ROOT, g['url'], 'gioi-thieu.html'), 'w', encoding='utf-8').write(page)

# ---------- trang chủ ----------
cards = []
for g in games:
    ext = g['url'].startswith('http')
    tgt = ' target="_blank" rel="noopener"' if ext else ''
    cover = (f'<img src="{E(g["cover"])}" alt="Ảnh game {E(g["title"])}" width="800" height="450" loading="lazy">'
             if g.get('cover') else E(g['title'][0]))
    ctl = f'<div class="ctl">{E(g["controls"])}</div>' if g.get('controls') else ''
    cards.append(f'''<a class="card" href="{E(g["url"])}"{tgt}>
<div class="cv">{cover}</div>
<div class="bd"><div class="tag">{E(g["genre"])}</div><h3>{E(g["title"])}</h3><p>{E(g["desc"])}</p>{ctl}<span class="play">Chơi ngay</span></div></a>''')
cards.append('<div class="card soon"><div>✦</div><div>Game mới sắp ra mắt</div></div>')
credits = '<br>'.join(E(g['title'] + ' — ' + g['credit']) for g in games if g.get('credit'))
ld = [
    {'@context': 'https://schema.org', '@type': 'WebSite', 'name': NAME, 'alternateName': ['Kho game F2P', 'Kho game online miễn phí'], 'url': SITE + '/', 'inLanguage': 'vi'},
    {'@context': 'https://schema.org', '@type': 'ItemList', 'name': 'Danh sách game trong ' + NAME,
     'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'url': absu(g['url']), 'name': g['title']} for i, g in enumerate(games)]},
]
names = ', '.join(g['title'] for g in games)
about = []
for g in games:
    ext = g['url'].startswith('http')
    links = f'<a href="{E(g["url"])}">Chơi {E(g["title"])}</a>'
    if not ext and g.get('highlights'):
        links += f' · <a href="{E(intro_href(g))}">Giới thiệu &amp; cách chơi</a>'
    about.append(f'<article class="gi"><h3>{E(g["title"])}</h3><div class="tag">{E(g["genre"])}</div>'
                 f'<p>{E(g["about"])}</p><p>{links}</p></article>')
page = open(os.path.join(ROOT, 'templates', 'home.html'), encoding='utf-8').read()
page = (page.replace('{{CARDS}}', '\n'.join(cards)).replace('{{ABOUT}}', '\n'.join(about)).replace('{{CREDITS}}', credits)
        .replace('{{LD}}', json.dumps(ld, ensure_ascii=False)).replace('{{NAMES}}', E(names))
        .replace('{{COUNT}}', str(len(games))).replace('{{SITE}}', SITE))
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(page)

# ---------- sơ đồ trang ----------
urls = [SITE + '/'] + [absu(g['url']) for g in games if not g['url'].startswith('http')] + [SITE + '/gioi-thieu', SITE + '/chinh-sach-bao-mat']
for g in games:
    if not g['url'].startswith('http') and os.path.exists(os.path.join(ROOT, g['url'], 'credits.html')):
        urls.append(absu(g['url']) + 'credits')
    if not g['url'].startswith('http') and g.get('highlights'):
        urls.append(absu(intro_href(g)))
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
sm += [f'  <url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>' for u in urls]
sm.append('</urlset>')
open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8').write('\n'.join(sm) + '\n')
print('Đã tạo lại trang chủ, sitemap (%d địa chỉ) và thẻ SEO cho %d game.' % (len(urls), len(games)))
