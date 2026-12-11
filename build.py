#!/usr/bin/env python3
"""Tạo lại trang chủ, trang thể loại, trang 404, sơ đồ trang, ảnh bìa WebP và thẻ tìm kiếm cho từng game từ games.json.
Chạy: python3 build.py  (sau mỗi lần thêm/sửa game)"""
import datetime
import html
import json
import os
import re
import unicodedata

SITE = 'https://khogamef2p.pages.dev'
NAME = 'Kho Game F2P'
ROOT = os.path.dirname(os.path.abspath(__file__))
TODAY = datetime.date.today().isoformat()
games = json.load(open(os.path.join(ROOT, 'games.json'), encoding='utf-8'))
E = html.escape
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;600;700&family=Playfair+Display:ital,wght@0,700;1,500&display=swap" rel="stylesheet">')
ADS_HEAD = ('<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-1132142690787198" crossorigin="anonymous"></script>\n'
            '<meta name="google-adsense-account" content="ca-pub-1132142690787198">')


def absu(u):
    return u if u.startswith('http') else SITE + '/' + u.lstrip('/')


# ---------- kiểm tra games.json ----------
REQUIRED = ['slug', 'title', 'genre', 'desc', 'url', 'about', 'keywords', 'genre_en', 'tags', 'added']
_bad = []
for g in games:
    miss = [k for k in REQUIRED if not g.get(k)]
    if miss:
        _bad.append(f"- {g.get('title') or g.get('slug') or '?'}: thiếu {', '.join(miss)}")
        continue
    if g.get('cover') and not g['cover'].startswith('http') and not os.path.exists(os.path.join(ROOT, g['cover'])):
        _bad.append(f"- {g['title']}: không thấy ảnh bìa {g['cover']}")
    if not g['url'].startswith('http') and not os.path.exists(os.path.join(ROOT, g['url'], 'index.html')):
        _bad.append(f"- {g['title']}: không thấy {g['url']}index.html")
    for k in ('added', 'updated'):
        if g.get(k):
            try:
                datetime.date.fromisoformat(g[k])
            except ValueError:
                _bad.append(f"- {g['title']}: '{k}' phải có dạng NĂM-THÁNG-NGÀY, ví dụ 2026-12-11")
if len({g.get('slug') for g in games}) != len(games):
    _bad.append('- có hai game trùng "slug"')
if _bad:
    raise SystemExit('games.json còn lỗi, sửa rồi chạy lại python3 build.py:\n' + '\n'.join(_bad))

# ---------- ảnh bìa WebP (nhẹ hơn PNG nhiều lần) ----------
try:
    from PIL import Image
except ImportError:
    Image = None
    print('Chưa có thư viện Pillow (pip install pillow): bỏ qua bước tạo ảnh WebP, trang vẫn dùng ảnh gốc.')


def webp_of(g):
    """Ảnh bìa WebP nằm ở img/covers/<slug>.webp (tạo mới khi ảnh gốc đổi). Trả về đường dẫn hoặc None."""
    cover = g.get('cover')
    if not cover or cover.startswith('http') or cover.endswith('.webp'):
        return None
    src = os.path.join(ROOT, cover)
    rel = f"img/covers/{g['slug']}.webp"
    dst = os.path.join(ROOT, rel)
    if Image and (not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src)):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        im = Image.open(src).convert('RGB')
        if im.width > 800:
            im = im.resize((800, round(im.height * 800 / im.width)), Image.LANCZOS)
        im.save(dst, 'WEBP', quality=80, method=6)
    return rel if os.path.exists(dst) else None


for g in games:
    g['_webp'] = webp_of(g)

# ---------- thể loại ----------
# Mỗi nhãn trong "tags" của games.json là một thể loại (nút lọc trên trang chủ).
# Thể loại có từ 2 game trở lên được tạo trang riêng the-loai/<slug>.html để Google tìm thấy
# với các từ khoá như "game 3d online", "game nhập vai miễn phí".
CATS = {
    '3D': ('game-3d', 'Game 3D online miễn phí', 'Các game 3D chơi ngay trên trình duyệt, không cần tải, không cần cài đặt: nhập vai thế giới mở, đánh quái trong hầm ngục, nhảy đảo, mô phỏng bán hàng. Chơi được cả trên điện thoại lẫn máy tính.'),
    'Nhập vai': ('game-nhap-vai', 'Game nhập vai (RPG) online miễn phí', 'Game nhập vai có cốt truyện, lên cấp, chọn kỹ năng và đánh trùm, chơi miễn phí ngay trên trình duyệt. Có cả nhập vai hành động thời gian thực lẫn nhập vai đánh theo lượt.'),
    'Hành động': ('game-hanh-dong', 'Game hành động online miễn phí', 'Game hành động chặt chém, né đòn, tung tuyệt kỹ và đánh trùm, chơi ngay trên trình duyệt máy tính hoặc điện thoại mà không cần cài đặt.'),
    'Phiêu lưu': ('game-phieu-luu', 'Game phiêu lưu online miễn phí', 'Game phiêu lưu khám phá thế giới và vượt chướng ngại, chơi miễn phí trên trình duyệt, không cần tải.'),
    'Theo lượt': ('game-danh-theo-luot', 'Game đánh theo lượt online miễn phí', 'Game chiến thuật đánh theo lượt: thu phục quái vật, luyện cấp, tiến hoá và thách đấu, chơi miễn phí trên trình duyệt.'),
    'Trẻ em': ('game-cho-tre-em', 'Game cho trẻ em online miễn phí', 'Game dễ chơi, vui vẻ, hợp với các bạn nhỏ, chơi ngay trên trình duyệt không cần tải.'),
    'Nấu ăn': ('game-nau-an-ban-hang', 'Game nấu ăn, bán hàng online miễn phí', 'Game nấu ăn và bán hàng: phục vụ khách, kiếm tiền, nâng cấp quầy hàng, chơi miễn phí trên trình duyệt.'),
    'Bắn súng': ('game-ban-sung', 'Game bắn súng online miễn phí', 'Game bắn súng, sinh tồn, bắn quái chơi miễn phí ngay trên trình duyệt máy tính và điện thoại.'),
    'Pixel': ('game-pixel', 'Game pixel online miễn phí', 'Game đồ hoạ pixel cổ điển có cốt truyện, chơi miễn phí trên trình duyệt, không cần tải.'),
}


def slugify(t):
    t = unicodedata.normalize('NFD', t.lower().replace('đ', 'd')).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')


def cat_info(t):
    return CATS.get(t) or ('game-' + slugify(t), f'Game {t.lower()} online miễn phí',
                           f'Các game {t.lower()} chơi miễn phí ngay trên trình duyệt, không cần tải.')


ALL_TAGS = []
for g in games:
    for t in g['tags']:
        if t not in ALL_TAGS:
            ALL_TAGS.append(t)
TAG_COUNT = {t: sum(t in g['tags'] for g in games) for t in ALL_TAGS}
ALL_TAGS.sort(key=lambda t: -TAG_COUNT[t])
CAT_PAGES = [t for t in ALL_TAGS if TAG_COUNT[t] >= 2]


def cat_href(t, pre=''):
    return f'{pre}the-loai/{cat_info(t)[0]}'


def intro_href(g):
    return g['url'] + 'gioi-thieu'


def has_intro(g):
    return not g['url'].startswith('http') and g.get('highlights')


def picture(g, src_pre, attrs):
    """Ảnh bìa: bản WebP cho trình duyệt hỗ trợ, ảnh gốc cho trình duyệt cũ."""
    src = g['cover'] if g['cover'].startswith('http') else src_pre + g['cover']
    img = f'<img src="{E(src)}" alt="Ảnh game {E(g["title"])}" width="800" height="450" {attrs}>'
    if g.get('_webp'):
        return f'<picture><source srcset="{E(src_pre + g["_webp"])}" type="image/webp">{img}</picture>'
    return img


def card(g, pre='', eager=False):
    """Thẻ game dùng chung cho trang chủ, trang thể loại và trang 404. pre: tiền tố đường dẫn ('' / '../' / '/')."""
    ext = g['url'].startswith('http')
    href = g['url'] if ext else pre + g['url']
    tgt = ' target="_blank" rel="noopener"' if ext else ''
    load = 'loading="eager" fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    cover = picture(g, pre, load) if g.get('cover') else E(g['title'][0])
    ctl = f'<div class="ctl">{E(g["controls"])}</div>' if g.get('controls') else ''
    search = ' '.join([g['title'], g['desc'], g['genre'], g['keywords'], ' '.join(g['tags'])])
    return (f'<a class="card" href="{E(href)}"{tgt} data-slug="{E(g["slug"])}" data-tags="{E("|".join(g["tags"]))}" '
            f'data-added="{E(g["added"])}" data-updated="{E(g.get("updated", ""))}" data-s="{E(search)}">\n'
            f'<div class="cv">{cover}<span class="badge" hidden></span></div>\n'
            f'<div class="bd"><div class="tag">{" · ".join(E(t) for t in g["tags"])}</div><h3>{E(g["title"])}</h3>'
            f'<p>{E(g["desc"])}</p>{ctl}<span class="play">▶ Chơi ngay</span></div></a>')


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
             'article a{color:#8fc3ff}article .hero img{width:100%;height:auto;border-radius:14px;border:1px solid var(--line);display:block;margin:18px 0}'
             'article .tag{margin-top:10px}article .tag a{color:var(--gold);text-decoration:none;border-bottom:1px dashed rgba(255,224,138,.5)}'
             'article .play{display:inline-block;text-decoration:none;color:#2a1d05;font-size:16px;padding:12px 28px}'
             'article ul{padding-left:22px}article li{margin:4px 0}.more{display:flex;flex-wrap:wrap;gap:10px;padding:0;list-style:none}'
             '.more a{display:inline-block;border:1px solid var(--line);border-radius:999px;padding:6px 14px;text-decoration:none}')

for g in games:
    if not has_intro(g):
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
    more = ''.join(f'<li><a href="{E(absu(intro_href(o)) if has_intro(o) else o["url"])}">{E(o["title"])}</a></li>' for o in others)
    eager = 'loading="eager" fetchpriority="high"'
    cover = '<div class="hero">' + picture(g, '../../', eager) + '</div>' if g.get('cover') else ''
    tags = ' · '.join(f'<a href="{cat_href(t, "../../")}">{E(t)}</a>' if t in CAT_PAGES else E(t) for t in g['tags'])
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
<meta name="theme-color" content="#0b1020">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
{ADS_HEAD}
<script src="../../ads.js" async></script>
{FONTS}
<link rel="stylesheet" href="../../templates/style.css"><style>{INTRO_CSS}</style>
</head><body><article>
<p><a href="{SITE}/">‹ {NAME}</a> / {E(g['title'])}</p>
<h1>{E(g['title'])}</h1>
<div class="tag">{tags} · Miễn phí · Không cần tải</div>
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
feat = next((g for g in games if g.get('featured')), games[0])
ftgt = ' target="_blank" rel="noopener"' if feat['url'].startswith('http') else ''
fpic = picture(feat, '', 'loading="eager" fetchpriority="high"') if feat.get('cover') else ''
f_more = (f'<a class="ghost" href="{E(intro_href(feat))}">Giới thiệu &amp; cách chơi</a>'
          if has_intro(feat) else '')
hero = f'''<section class="feat" aria-label="Game nổi bật">
  <a class="feat-cv" href="{E(feat["url"])}" data-slug="{E(feat["slug"])}"{ftgt} tabindex="-1" aria-hidden="true">{fpic}</a>
  <div class="feat-bd">
    <div class="kick">★ Game nổi bật</div>
    <h2>{E(feat["title"])}</h2>
    <div class="tag">{" · ".join(E(t) for t in feat["tags"])}</div>
    <p>{E(feat["desc"])}</p>
    <div class="btns"><a class="play" href="{E(feat["url"])}" data-slug="{E(feat["slug"])}"{ftgt}>▶ Chơi ngay</a>{f_more}</div>
  </div>
</section>'''
chips = [f'<button type="button" class="chip on" data-tag="" aria-pressed="true">Tất cả <b>{len(games)}</b></button>']
chips += [f'<button type="button" class="chip" data-tag="{E(t)}" aria-pressed="false">{E(t)} <b>{TAG_COUNT[t]}</b></button>' for t in ALL_TAGS]
cards = [card(g, '', eager=i < 3) for i, g in enumerate(games)]
cards.append('<div class="card soon"><div>✦</div><div>Game mới sắp ra mắt</div></div>')
catlinks = ''.join(
    f'<li><a href="{cat_href(t)}">{E(cat_info(t)[1].replace(" online miễn phí", ""))}</a>: '
    f'{E(", ".join(g["title"] for g in games if t in g["tags"]))}</li>' for t in CAT_PAGES)
footcats = ''.join(f'<a href="{cat_href(t)}">{E(cat_info(t)[1].replace(" online miễn phí", ""))}</a>' for t in CAT_PAGES)
credits = '<br>'.join(E(g['title'] + ' — ' + g['credit']) for g in games if g.get('credit'))
ld = [
    {'@context': 'https://schema.org', '@type': 'WebSite', 'name': NAME, 'alternateName': ['Kho game F2P', 'Kho game online miễn phí'], 'url': SITE + '/', 'inLanguage': 'vi'},
    {'@context': 'https://schema.org', '@type': 'ItemList', 'name': 'Danh sách game trong ' + NAME,
     'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'url': absu(g['url']), 'name': g['title']} for i, g in enumerate(games)]},
]
names = ', '.join(g['title'] for g in games)
about = []
for g in games:
    links = f'<a href="{E(g["url"])}">Chơi {E(g["title"])}</a>'
    if has_intro(g):
        links += f' · <a href="{E(intro_href(g))}">Giới thiệu &amp; cách chơi</a>'
    about.append(f'<article class="gi"><h3>{E(g["title"])}</h3><div class="tag">{E(g["genre"])}</div>'
                 f'<p>{E(g["about"])}</p><p>{links}</p></article>')
page = open(os.path.join(ROOT, 'templates', 'home.html'), encoding='utf-8').read()
for k, v in {'HERO': hero, 'CHIPS': '\n'.join(chips), 'CARDS': '\n'.join(cards), 'ABOUT': '\n'.join(about),
             'CATLINKS': catlinks, 'FOOTCATS': footcats, 'CREDITS': credits, 'LD': json.dumps(ld, ensure_ascii=False),
             'NAMES': E(names), 'COUNT': str(len(games)), 'SITE': SITE, 'FONTS': FONTS, 'ADS_HEAD': ADS_HEAD}.items():
    page = page.replace('{{' + k + '}}', v)
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(page)

# ---------- trang thể loại ----------
os.makedirs(os.path.join(ROOT, 'the-loai'), exist_ok=True)
keep = set()
for t in CAT_PAGES:
    slug, h1, intro = cat_info(t)
    keep.add(slug + '.html')
    url = SITE + '/' + cat_href(t)
    lst = [g for g in games if t in g['tags']]
    ld = [
        {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': h1, 'url': url, 'inLanguage': 'vi',
         'isPartOf': {'@type': 'WebSite', 'name': NAME, 'url': SITE + '/'}},
        {'@context': 'https://schema.org', '@type': 'ItemList', 'name': h1,
         'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'url': absu(g['url']), 'name': g['title']} for i, g in enumerate(lst)]},
        {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': NAME, 'item': SITE + '/'},
            {'@type': 'ListItem', 'position': 2, 'name': h1, 'item': url}]},
    ]
    desc = f"{h1}: {', '.join(g['title'] for g in lst)}. {intro}"[:300]
    other = ''.join(f'<li><a href="{cat_info(o)[0]}">{E(cat_info(o)[1].replace(" online miễn phí", ""))}</a></li>' for o in CAT_PAGES if o != t)
    detail = ''.join(f'<article class="gi"><h3>{E(g["title"])}</h3><p>{E(g["about"])}</p><p><a href="{E(g["url"] if g["url"].startswith("http") else "../" + g["url"])}">Chơi {E(g["title"])}</a>'
                     + (f' · <a href="../{E(intro_href(g))}">Giới thiệu &amp; cách chơi</a>' if has_intro(g) else '') + '</p></article>' for g in lst)
    page = f'''<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(h1)} — {len(lst)} game chơi ngay | {NAME}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{E(h1)} | {NAME}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{url}">
{f'<meta property="og:image" content="{absu(lst[0]["cover"])}"><meta name="twitter:card" content="summary_large_image">' if lst[0].get('cover') else ''}
<meta name="theme-color" content="#0b1020">
<link rel="icon" href="../games/linh-thu-ky/assets/i_ball.png">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
{ADS_HEAD}
<script src="../ads.js" async></script>
{FONTS}
<link rel="stylesheet" href="../templates/style.css">
</head><body>
<header class="sub"><p class="crumb"><a href="../">‹ {NAME}</a> / Thể loại</p><h1>{E(h1)}</h1><p>{E(intro)}</p><div class="rule"></div></header>
<main>
<div class="grid">
{chr(10).join(card(g, '../', eager=i < 3) for i, g in enumerate(lst))}
</div>
<div class="ad-slot" aria-label="Quảng cáo"></div>
<div class="info">
<section><h2>Giới thiệu các game {E(t if t.isupper() else t.lower())}</h2>{detail}</section>
<section><h2>Thể loại khác</h2><ul>{other}<li><a href="../">Tất cả game trong {NAME}</a></li></ul></section>
</div>
</main>
<footer><nav><a href="../">Trang chủ</a>·<a href="../gioi-thieu">Giới thiệu</a>·<a href="../chinh-sach-bao-mat">Chính sách bảo mật</a></nav>Phần mềm &amp; thiết kế: Phạm Vũ Hoài Nam</footer>
<script src="../templates/hub.js" defer></script>
</body></html>
'''
    open(os.path.join(ROOT, 'the-loai', slug + '.html'), 'w', encoding='utf-8').write(page)
for f in os.listdir(os.path.join(ROOT, 'the-loai')):  # xoá trang thể loại không còn dùng
    if f.endswith('.html') and f not in keep:
        os.remove(os.path.join(ROOT, 'the-loai', f))

# ---------- trang 404 (gợi ý các game thay vì trang trống) ----------
page404 = f'''<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Không tìm thấy trang — {NAME}</title><meta name="robots" content="noindex">
<meta name="theme-color" content="#0b1020"><link rel="icon" href="/games/linh-thu-ky/assets/i_ball.png">
{FONTS}
<link rel="stylesheet" href="/templates/style.css"></head>
<body><header class="sub"><h1>404</h1><p>Trang này không tồn tại. Có thể game đã đổi địa chỉ. Bạn thử một game dưới đây nhé.</p><div class="rule"></div>
<p style="margin-top:24px"><a class="play" style="text-decoration:none" href="/">Về {NAME}</a></p></header>
<main><div class="grid">
{chr(10).join(card(g, '/') for g in games)}
</div></main>
<script src="/templates/hub.js" defer></script>
</body></html>
'''
open(os.path.join(ROOT, '404.html'), 'w', encoding='utf-8').write(page404)

# ---------- sơ đồ trang ----------
urls = [SITE + '/'] + [absu(g['url']) for g in games if not g['url'].startswith('http')] + [SITE + '/gioi-thieu', SITE + '/chinh-sach-bao-mat']
for g in games:
    if not g['url'].startswith('http') and os.path.exists(os.path.join(ROOT, g['url'], 'credits.html')):
        urls.append(absu(g['url']) + 'credits')
    if has_intro(g):
        urls.append(absu(intro_href(g)))
urls += [SITE + '/' + cat_href(t) for t in CAT_PAGES]
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
sm += [f'  <url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>' for u in urls]
sm.append('</urlset>')
open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8').write('\n'.join(sm) + '\n')
print('Đã tạo lại trang chủ, %d trang thể loại, trang 404, sitemap (%d địa chỉ) và thẻ SEO cho %d game.'
      % (len(CAT_PAGES), len(urls), len(games)))
