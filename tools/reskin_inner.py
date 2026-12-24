#!/usr/bin/env python3
"""Move every inner page (articles, legal, support, download, landing pages) to the new look.
Rewrites the shared header/footer partials in place, drops the old Google Fonts link and adds
the events script. Page bodies, scripts, metadata and the download logic are not touched.
Rerunnable."""
import re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent

HEADER = '''<!-- partial:header -->
<header class="site-header" id="site-header" role="banner">
  <div class="site-header-in">
    <a href="/" class="site-brand" aria-label="VetGPT home">
      <img src="/v2/assets/8373625a82b1.webp" alt="" width="34" height="34">
      <span class="site-wordmark">Vet<span class="g">GPT</span><sup>TM</sup></span>
    </a>
    <nav class="site-nav" id="site-nav" aria-label="Primary">
      <ul>
        <li><a href="/#tour">How it works</a></li>
        <li><a href="/keepers/">Exotic pets</a></li>
        <li><a href="/blog/">Blog &amp; guides</a></li>
        <li><a href="/#pricing">Pricing</a></li>
      </ul>
    </nav>
    <a href="/download/?utm_source=site&amp;utm_medium=inner&amp;utm_campaign=nav" class="site-cta" data-placement="nav">Get the app</a>
    <button class="site-menu-btn" type="button" aria-expanded="false" aria-controls="site-nav" aria-label="Open menu"><span></span></button>
  </div>
</header>
<script>(function(){var h=document.getElementById('site-header');if(!h)return;var p=location.pathname;if(/^\\/blog\\//.test(p)){var a=h.querySelector('a[href="/blog/"]');if(a)a.setAttribute('aria-current','page');}var b=h.querySelector('.site-menu-btn');if(b)b.addEventListener('click',function(){var o=h.classList.toggle('open');b.setAttribute('aria-expanded',o?'true':'false');b.setAttribute('aria-label',o?'Close menu':'Open menu');});})();</script>
<!-- /partial:header -->'''

def footer(old):
    f = old
    f = f.replace('<img src="/logo-nav.png" alt="" width="30" height="30">', '<img src="/v2/assets/8373625a82b1.webp" alt="" width="34" height="34">')
    f = f.replace('<sup>&trade;</sup>', '<sup>TM</sup>')
    f = re.sub(r'<p>An AI pet health assistant[^<]*</p>', '<p>AI pet health assistant for all animals. Ask what to do next, and keep every weight, medication and vet visit in one place.</p>', f)
    f = f.replace('<li><a href="/keepers/">Keepers</a></li>', '<li><a href="/keepers/">Exotic pets</a></li>')
    f = f.replace('<li><a href="/blog/">Blog</a></li>', '<li><a href="/blog/">Blog &amp; guides</a></li>')
    f = re.sub(r'<p class="site-footer-honest">[^<]*</p>', '<p class="site-footer-honest">Not a vet. AI guidance only. Your vet decides on medication and dosing.</p>', f)
    f = re.sub(r'<p class="site-footer-note">[^<]*</p>', '<p class="site-footer-note">General guidance from an AI, not an examination. Not a veterinary service.</p>', f)
    return f

n = 0
for p in sorted(list(ROOT.glob('*.html')) + list(ROOT.glob('blog/*.html'))):
    s = p.read_text(encoding='utf-8')
    if '<!-- partial:header -->' not in s:
        continue
    s = re.sub(r'<!-- partial:header -->.*?<!-- /partial:header -->', lambda m: HEADER, s, count=1, flags=re.S)
    s = re.sub(r'<!-- partial:footer -->.*?<!-- /partial:footer -->', lambda m: footer(m.group(0)), s, count=1, flags=re.S)
    s = re.sub(r'\s*<link rel="preconnect" href="https://fonts\.(googleapis|gstatic)\.com"[^>]*>', '', s)
    s = re.sub(r'\s*<link[^>]*href="https://fonts\.googleapis\.com/css2[^"]*"[^>]*>(\s*<noscript>.*?</noscript>)?', '', s, flags=re.S)
    if '/v2/events.js' not in s:
        s = s.replace('</head>', '<script defer src="/v2/events.js"></script>\n</head>', 1)
    p.write_text(s, encoding='utf-8')
    n += 1
print('pages reskinned:', n)
