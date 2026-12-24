#!/usr/bin/env python3
"""Build Astra's five-page design into this site.

Usage: python3 tools/build_v2.py <astra site folder> [--publish]

Rerunnable: reads Astra's package and the live pages at git ref LIVE_REF, writes
index.html, keepers.html, blog/index.html, blog/bearded-dragon-daily-log.html and /v2/ assets.
download.html, vercel.json, .well-known, robots and every other page are not touched.
Without --publish every built page keeps noindex.
"""
import re, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = Path(sys.argv[1]).expanduser()
PUBLISH = '--publish' in sys.argv
LIVE_REF = 'live-2026-12-13'

PAGES = {  # astra file -> (output path, live page to take metadata from, clean url)
    'index.html': ('index.html', 'index.html', '/'),
    'keepers.html': ('keepers.html', 'keepers.html', '/keepers/'),
    'blog.html': ('blog/index.html', 'blog/index.html', '/blog/'),
    'guide.html': ('blog/bearded-dragon-daily-log.html', None, '/blog/bearded-dragon-daily-log/'),
}
LINKS = {'index.html': '/', 'keepers.html': '/keepers/', 'blog.html': '/blog/',
         'guide.html': '/blog/bearded-dragon-daily-log/', 'download.html': '/download/'}

GTAG = '''<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=AW-18007593933"></script>
<script>
window.dataLayer = window.dataLayer || [];
function gtag(){dataLayer.push(arguments);}
gtag('js', new Date());
gtag('config', 'AW-18007593933');
gtag('config', 'G-LQK6G7TGL3');
</script>
'''
ICONS = '<link rel="icon" type="image/png" href="/favicon.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png">'

TESTIMONIALS = '''<section class="people" aria-labelledby="people-h"><div class="wrap">
<h2 id="people-h">Family and friends used it first.</h2>
<p class="people-lead">Their words and their animals, shown with their permission.</p>
<div class="people-grid">
<figure><img src="/jessica-avatar.png" alt="One of Jessica's guinea pigs" width="56" height="56" loading="lazy"><blockquote>When two of my guinea pigs fell ill at the same time, I had so many vet visits. All their info was already in one place and I never got them mixed up. The recording feature saved me. When the vet starts talking, my mind goes blank. Being able to go back and listen saved me.</blockquote><figcaption><b>Jessica</b> · guinea pig mom to Summer, Kimber &amp; Janie</figcaption></figure>
<figure><img src="/brody-avatar.jpg" alt="Brody, a chihuahua" width="56" height="56" loading="lazy"><blockquote>It feels like having a knowledgeable vet explain things without the stress of an actual visit. I can manage Brody's medications and food intake with ease. This app is a lifesaver.</blockquote><figcaption><b>Michael</b> · dog dad to Brody</figcaption></figure>
<figure><img src="/wola-avatar.jpg" alt="Wola, a dog" width="56" height="56" loading="lazy"><blockquote>Wola takes several critical medications every day and keeping track used to be overwhelming. Having an AI tool designed with my pets in mind makes managing her care so much easier.</blockquote><figcaption><b>Chase</b> · dog dad to Wola</figcaption></figure>
<figure><img src="/pumpkin-avatar.jpg" alt="Pumpkin, a tortoiseshell cat" width="56" height="56" loading="lazy"><blockquote>I love how it gives you real details about what's going on and multiple ways you can help fix it. It's not just tracking, it actually helps you understand your pet's health.</blockquote><figcaption><b>Darlene</b> · cat mom to Pumpkin</figcaption></figure>
</div></div></section>
<style>
.people{background:var(--paper,#faf9f4);color:var(--ink,#101d24);padding:clamp(56px,7vw,112px) 0}
.people h2{font-size:clamp(30px,3.6vw,52px);line-height:1.05;margin:0 0 12px;letter-spacing:-.02em}
.people-lead{font-size:18px;opacity:.72;margin:0 0 36px;max-width:60ch}
.people-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}
.people figure{margin:0;padding:26px;border-radius:22px;background:#fff;border:1px solid rgba(16,29,36,.1);display:grid;grid-template-columns:56px 1fr;gap:6px 16px;align-content:start}
.people figure img{width:56px;height:56px;border-radius:50%;object-fit:cover;grid-row:1/3}
.people blockquote{margin:0;font-size:17px;line-height:1.5}
.people figcaption{font-size:15px;opacity:.75;grid-column:2}
@media(max-width:800px){.people-grid{grid-template-columns:1fr}.people figure{padding:20px}}
</style>'''

ATTR = re.compile(r'\b(src|href|poster|data-src|data-load|data-clip)="([^"]*)"')


PHONE_HERO = '<style id="phone-hero">@media(max-width:800px){.hero.home{min-height:calc(100svh + 40px)!important}.hero.home .proof{background:rgba(255,253,248,.48)!important;-webkit-backdrop-filter:blur(4px) saturate(1.15)!important;backdrop-filter:blur(4px) saturate(1.15)!important}}</style>'

def fix_attr(m):
    name, val = m.group(1), m.group(2)
    if not val or re.match(r'^(https?:|/|#|data:|mailto:|tel:)', val):
        return m.group(0)
    v = val.replace('&amp;', '&')
    page, sep, rest = re.match(r'^([a-z]+\.html)?([?#]?)(.*)$', v).groups()
    if page in LINKS:
        out = LINKS[page] + (sep + rest if sep else '')
        return f'{name}="{out.replace("&", "&amp;")}"'
    return f'{name}="/v2/{val}"'


def live(path):
    return subprocess.run(['git', 'show', f'{LIVE_REF}:{path}'], cwd=ROOT, capture_output=True, text=True).stdout


def live_meta(path):
    h = live(path).split('</head>')[0]
    out = {}
    t = re.search(r'<title>(.*?)</title>', h, re.S)
    d = re.search(r'<meta name="description" content="([^"]*)"', h)
    out['title'] = t.group(1).strip() if t else None
    out['desc'] = d.group(1) if d else None
    social = re.findall(r'<meta (?:property="og:|name="twitter:)[^>]*>', h)
    ld = re.findall(r'<script type="application/ld\+json">.*?</script>', h, re.S)
    out['extra'] = '\n'.join(social + ld)
    return out


def build_page(name, out, meta_from, url):
    s = (SRC / name).read_text(encoding='utf-8')
    s = ATTR.sub(fix_attr, s)
    s = s.replace('url(assets/', 'url(/v2/assets/')
    s = re.sub(r'''(["'])(ui|assets|mini|mobile|photos)/''', r'\1/v2/\2/', s)  # paths inside inline scripts
    s = re.sub(r'''(["'])([a-z0-9-]+\.(?:webp|avif|png|jpg))\1''', r'\1/v2/\2\1', s)  # bare image names in inline scripts
    s = s.replace('href="https://vetgpt.app/blog/', 'href="/blog/')
    s = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="https://vetgpt.app{url}">', s)
    s = re.sub(r'<link rel="icon" href="[^"]*">', ICONS, s, count=1)
    extra = ''
    if meta_from:
        m = live_meta(meta_from)
        if m['title']:
            s = re.sub(r'<title>.*?</title>', f"<title>{m['title']}</title>", s, count=1, flags=re.S)
        if m['desc']:
            s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{m["desc"]}">', s, count=1)
        extra = m['extra']
    else:
        t = re.search(r'<title>(.*?)</title>', s).group(1)
        d = re.search(r'<meta name="description" content="([^"]*)"', s)
        extra = (f'<meta property="og:title" content="{t}"><meta property="og:type" content="article">'
                 f'<meta property="og:url" content="https://vetgpt.app{url}"><meta property="og:image" content="https://vetgpt.app/og-image.png">'
                 + (f'<meta property="og:description" content="{d.group(1)}">' if d else ''))
    s = s.replace('<head><meta charset="utf-8">', '<head><meta charset="utf-8">\n' + GTAG, 1)
    s = s.replace('</head>', extra + '\n<script defer src="/v2/events.js"></script></head>', 1)
    if PUBLISH:
        s = s.replace('<meta name="robots" content="noindex,nofollow">', '')
    if name == 'index.html':
        s, n = re.subn(r'<!-- testimonial-band[^>]*-->', TESTIMONIALS, s, count=1)
        assert n == 1, 'testimonial slot missing'
        # phones only (Josh, Dec 23): example card see-through and 40px lower so the animal shows
        s = s.replace('</head>', PHONE_HERO + '</head>', 1)
    assert 'gtag(' in s and '/v2/events.js' in s
    p = ROOT / out
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(s, encoding='utf-8')
    left = [v for _, v in ATTR.findall(s) if v and not re.match(r'^(https?:|/|#|data:|mailto:|tel:)', v)]
    print(f'{out}: {len(s)//1024} KB, leftover relative refs: {left[:5]}')


def build_assets():
    v2 = ROOT / 'v2'
    if v2.exists():
        shutil.rmtree(v2)
    shutil.copytree(SRC, v2, ignore=shutil.ignore_patterns('*.html', '.DS_Store'))
    js = {
        'portraits.js': [("(narrow?'mobile/':'')", "(narrow?'/v2/mobile/':'/v2/')")],
        'weekly-demo.js': [("'photos/'", "'/v2/photos/'"), ("'hero-loop.mp4'", "'/v2/hero-loop.mp4'")],
        'site.js': [("'download.html'+dest.search", "'/download/'+dest.search")],
    }
    for f, subs in js.items():
        t = (v2 / f).read_text(encoding='utf-8')
        for a, b in subs:
            assert a in t, (f, a)
            t = t.replace(a, b)
        (v2 / f).write_text(t, encoding='utf-8')
    shutil.copy(ROOT / 'tools' / 'events.js', v2 / 'events.js')


def sitemap():
    p = ROOT / 'sitemap.xml'
    s = p.read_text(encoding='utf-8')
    s = re.sub(r'\s*<url>\s*<loc>https://vetgpt\.app/download/</loc>.*?</url>', '', s, flags=re.S)
    g = 'https://vetgpt.app/blog/bearded-dragon-daily-log/'
    if g not in s:
        s = s.replace('</urlset>', f'  <url>\n    <loc>{g}</loc>\n    <changefreq>monthly</changefreq>\n    <priority>0.7</priority>\n  </url>\n</urlset>')
    p.write_text(s, encoding='utf-8')
    print('sitemap urls:', s.count('<loc>'))


build_assets()
for name, (out, meta_from, url) in PAGES.items():
    build_page(name, out, meta_from, url)
sitemap()
