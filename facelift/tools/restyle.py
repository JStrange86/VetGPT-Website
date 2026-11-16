#!/usr/bin/env python3
"""restyle.py - give every inner page of vetgpt.app the shared chrome (header, footer, site.css).

Stdlib only. Text-slicing, never a parser re-serialization, so every byte we do not
deliberately touch stays as it was (gtag, JSON-LD, canonical, OG/Twitter, favicon, body scripts).

Default run is a DRY RUN: output goes to facelift/out/site/<same relative path>.
    python3 facelift/tools/restyle.py
    python3 facelift/tools/restyle.py --only support.html --only blog/index.html
    python3 facelift/tools/restyle.py --report facelift/out/restyle-report.md
Integrator later applies in place:
    python3 facelift/tools/restyle.py --apply

Per page:
  (a) replace the chrome header (<header> or the top-level <nav class="nav">) with the header partial;
      pages where detection is ambiguous are logged, not guessed
  (b) replace the last <footer>...</footer> with the footer partial (inserted before </body> when absent)
  (c) inject the font link + preconnects + /site.css into <head> AFTER the page's own <style>
  (d) append a small override block (never edits the page's inline CSS)
  (e) add class "prose" to the one clear article container (blog .article-body, legal main.container,
      article.article); never forces it
  (f) head plumbing and body scripts untouched, with ONE documented exception: the five legacy
      mobile-menu lines whose target elements the header replacement removes (otherwise the first
      of them throws and kills the rest of the page's script, e.g. the blog index filter)
  (g) idempotent: re-running over an already restyled page replaces the partial regions in place
"""
import argparse
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
PARTIALS = os.path.join(REPO, 'facelift', 'partials')
OUT_DEFAULT = os.path.join(REPO, 'facelift', 'out', 'site')

# Pages that keep their own chrome tonight, with the reason.
SKIP = {
    'index.html': 'homepage: rebuilt tonight by the homepage agent',
    'index-new.html': 'homepage draft in progress (homepage agent)',
    'keepers.html': 'keepers landing: built tonight by the keepers agent',
    'reviewers.html': 'App Review utility, robots-disallowed; keeps its own plain layout',
    'share.html': 'app utility: renders shared reports fetched from the Supabase share function',
    'confirmation.html': 'auth utility: email-confirm redirect that opens the app',
    'tiktok-demo.html': 'internal TikTok publisher tool, noindex; not a site page (added by restyle.py)',
}
SKIP_DIRS = {'facelift', '.git', 'node_modules', '.vercel', '.well-known', '.playwright-mcp'}

FONT_URL = ('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..72,500;9..72,700'
            '&family=JetBrains+Mono:wght@500&family=Manrope:wght@400;500;600;700&display=swap')

HEAD_OPEN = '<!-- facelift:head -->'
HEAD_CLOSE = '<!-- /facelift:head -->'
HDR_OPEN, HDR_CLOSE = '<!-- partial:header -->', '<!-- /partial:header -->'
FTR_OPEN, FTR_CLOSE = '<!-- partial:footer -->', '<!-- /partial:footer -->'

# The legacy mobile-menu script lines (exact, whitespace-insensitive). Their targets (#nav,
# #menuBtn, #menuClose, #mobileMenu) are removed with the old header, so these lines would throw.
LEGACY_LINES = {
    "// Nav scroll",
    "const nav = document.getElementById('nav');",
    "window.addEventListener('scroll', () => { nav.classList.toggle('scrolled', window.scrollY > 50); });",
    "document.getElementById('menuBtn').addEventListener('click', () => document.getElementById('mobileMenu').classList.add('open'));",
    "document.getElementById('menuClose').addEventListener('click', () => document.getElementById('mobileMenu').classList.remove('open'));",
    "document.querySelectorAll('#mobileMenu a').forEach(a => a.addEventListener('click', () => document.getElementById('mobileMenu').classList.remove('open')));",
}

# Override rules, chosen by what the page's own CSS contains (normalized whitespace).
# Each: (predicate on normalized css / filename, css text, note)
def _overrides(css_norm, rel):
    rules = []
    if '.article-wrap {' in css_norm:
        rules.append(('.article-wrap{padding-top:40px}', 'article-wrap top pad 120->40 (nav no longer fixed)'))
    if '.blog-hero {' in css_norm:
        rules.append(('.blog-hero{padding-top:64px}', 'blog-hero top pad 140->64'))
    if '.page-wrap {' in css_norm:
        rules.append(('.page-wrap{padding-top:56px}', 'page-wrap top pad 120->56'))
    if '.nav-mid' in css_norm and '.hero {' in css_norm:
        rules.append(('.hero{padding-top:4.5rem}@media (max-width:768px){.hero{padding-top:3rem}}',
                      'species hero top pad 8rem->4.5rem'))
    if '.page-header {' in css_norm and 'position: fixed' in css_norm.split('.page-header {', 1)[1][:400]:
        rules.append(('main.container{padding-top:3.5rem}', 'legal container top pad 7rem->3.5rem (header no longer fixed)'))
    if '.btn-appstore {' in css_norm or '.btn-appstore{' in css_norm:
        rules.append(('body{display:block;padding:0}.wrap{margin:64px auto 80px;padding:0 20px}',
                      'download: body no longer a centered flex column'))
    if rel == 'creators.html':
        rules.append(('.page{padding-top:32px}', 'creators one-pager top pad'))
    return rules


def read(p):
    with open(p, 'r', encoding='utf-8') as f:
        return f.read()


def load_partial(name, open_mark, close_mark):
    txt = read(os.path.join(PARTIALS, name))
    if open_mark not in txt or close_mark not in txt:
        sys.exit('partial %s is missing its %s markers' % (name, open_mark))
    return txt.strip('\n')


def find_matching(html, tag, start):
    """Given index of '<tag' at start, return index just past its matching close tag (depth-aware)."""
    pat = re.compile(r'<(/?)%s(?=[\s>/])' % re.escape(tag), re.I)
    depth = 0
    pos = start
    while True:
        m = pat.search(html, pos)
        if not m:
            return None
        if m.group(1) == '':
            depth += 1
        else:
            depth -= 1
            if depth == 0:
                end = html.find('>', m.end())
                return end + 1 if end != -1 else None
        pos = m.end()


def tag_class(html, start):
    end = html.find('>', start)
    m = re.search(r'class\s*=\s*["\']([^"\']*)["\']', html[start:end])
    return m.group(1) if m else ''


def first_index(html, patterns, start, end):
    best = None
    for p in patterns:
        m = re.compile(p, re.I).search(html, start, end)
        if m and (best is None or m.start() < best):
            best = m.start()
    return best


def detect_header(html, body_s, body_e):
    """Return (start, end, how) of the chrome header, or (None, None, reason)."""
    content_start = first_index(html, [r'<main[\s>]', r'<h1[\s>]', r'<section[\s>]', r'<article[\s>]'], body_s, body_e)
    limit = content_start if content_start is not None else body_e
    # 1. a <header> before the content starts
    m = re.compile(r'<header(?=[\s>])', re.I).search(html, body_s, limit)
    if m:
        end = find_matching(html, 'header', m.start())
        if end is None:
            return None, None, 'unclosed <header>'
        return m.start(), end, '<header class="%s">' % tag_class(html, m.start())
    # 2. a top-level <nav class="nav..."> before the content starts (species template)
    m = re.compile(r'<nav(?=[\s>])', re.I).search(html, body_s, limit)
    if m:
        cls = tag_class(html, m.start())
        if 'nav' in cls.split() or cls.startswith('nav'):
            end = find_matching(html, 'nav', m.start())
            if end is None:
                return None, None, 'unclosed <nav>'
            return m.start(), end, '<nav class="%s">' % cls
        return None, None, 'first <nav> is not chrome (class="%s")' % cls
    # 3. nothing before the content: no chrome header on this page
    if re.compile(r'<header(?=[\s>])', re.I).search(html, body_s, body_e):
        return None, None, 'only <header> is inside the content (not chrome)'
    return None, None, 'none'


def detect_footer(html, body_s, body_e):
    starts = [m.start() for m in re.compile(r'<footer(?=[\s>])', re.I).finditer(html, body_s, body_e)]
    if not starts:
        return None, None, 'none'
    s = starts[-1]
    e = find_matching(html, 'footer', s)
    if e is None:
        return None, None, 'unclosed <footer>'
    main_close = html.rfind('</main>', body_s, body_e)
    if main_close != -1 and s < main_close:
        return None, None, 'last <footer> sits inside <main> (not chrome)'
    if re.search(r'<h1(?=[\s>])', html[s:e], re.I):
        return None, None, '<footer> contains an <h1>'
    return s, e, '<footer class="%s">' % tag_class(html, s)


def strip_mobile_menu(html, pos, body_e):
    """Remove an orphan <div class="mobile-menu" id="mobileMenu"> that immediately follows pos."""
    m = re.compile(r'\s*<div[^>]*(?:id=["\']mobileMenu["\']|class=["\'][^"\']*mobile-menu)[^>]*>', re.I).match(html, pos, body_e)
    if not m:
        return html, False
    end = find_matching(html, 'div', m.start() + len(m.group(0)) - len(m.group(0).lstrip()))
    if end is None:
        return html, False
    return html[:m.start()] + html[end:], True


def head_block(override_css):
    lines = [
        HEAD_OPEN,
        '<link rel="preconnect" href="https://fonts.googleapis.com">',
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>',
        '<link rel="stylesheet" href="%s">' % FONT_URL,
        '<link rel="stylesheet" href="/site.css">',
    ]
    if override_css:
        lines.append('<style id="facelift-override">%s</style>' % override_css)
    lines.append(HEAD_CLOSE)
    return '\n'.join('    ' + l for l in lines) + '\n'


def strip_old_fonts(head):
    """Remove the page's old Google Fonts links (Outfit / DM Sans / old JetBrains loads)."""
    n = 0
    out = []
    link_rx = re.compile(r'<link\b[^>]*fonts\.g(?:oogleapis|static)\.com[^>]*>')
    empty_ns = re.compile(r'<noscript>\s*</noscript>')
    for line in head.split('\n'):
        new, k = link_rx.subn('', line)
        if k:
            n += k
            # noscript wrappers that only held font links are now empty (download.html nests two)
            for _ in range(3):
                new = empty_ns.sub('', new)
            if not new.strip():
                continue  # the whole line was font plumbing: drop it, do not leave a blank
        out.append(new)
    return '\n'.join(out), n


def replace_region(html, open_mark, close_mark, new):
    s = html.find(open_mark)
    e = html.find(close_mark)
    if s == -1 or e == -1 or e < s:
        return html, False
    e += len(close_mark)
    return html[:s] + new + html[e:], True


def process(rel, html, header_partial, footer_partial, keep_fonts):
    """Return (new_html, result dict)."""
    r = {'page': rel, 'header': 'N', 'footer': 'N', 'prose': 'N', 'warn': [], 'notes': []}
    body_m = re.search(r'<body[^>]*>', html, re.I)
    head_close = html.find('</head>')
    if not body_m or head_close == -1:
        r['warn'].append('no <body> or </head>; skipped')
        return html, r

    # ----- idempotency: already restyled? replace regions and refresh -----
    already = HDR_OPEN in html
    if already:
        r['notes'].append('re-run: partials refreshed in place')
        html, _ = replace_region(html, HDR_OPEN, HDR_CLOSE, header_partial)
        html, _ = replace_region(html, FTR_OPEN, FTR_CLOSE, footer_partial)
        r['header'] = r['footer'] = 'Y'

    # ----- head: fonts + site.css after the page's own <style> -----
    head = html[:html.find('</head>')]
    rest = html[html.find('</head>'):]
    css_norm = ' '.join(re.findall(r'<style[^>]*>(.*?)</style>', head, re.S | re.I))
    css_norm = re.sub(r'\s+', ' ', css_norm).replace('{ ', '{').replace(' {', ' {')
    css_norm = re.sub(r'\s*\{\s*', ' {', css_norm)
    rules = _overrides(css_norm, rel)
    override_css = ''.join(c for c, _ in rules)
    for _, note in rules:
        r['notes'].append(note)
    if HEAD_OPEN in head:
        head, _ = replace_region(head, HEAD_OPEN, HEAD_CLOSE, head_block(override_css).strip())
    else:
        if not keep_fonts:
            head, n = strip_old_fonts(head)
            if n:
                r['notes'].append('%d old font <link>s removed' % n)
        last_style = head.rfind('</style>')
        if last_style != -1:
            ins = last_style + len('</style>')
            head = head[:ins] + '\n' + head_block(override_css).rstrip('\n') + head[ins:]
        else:
            head = head.rstrip() + '\n' + head_block(override_css)
            r['warn'].append('no <style> in head; chrome links appended at end of head')
    html = head + rest

    if already:
        return html, r

    # ----- body: header -----
    body_m = re.search(r'<body[^>]*>', html, re.I)
    body_s = body_m.end()
    body_e = html.rfind('</body>')
    if body_e == -1:
        r['warn'].append('no </body>')
        return html, r
    hs, he, how = detect_header(html, body_s, body_e)
    if hs is not None:
        html = html[:hs] + header_partial + html[he:]
        r['header'] = 'Y'
        r['notes'].append('header replaced ' + how)
        html, removed = strip_mobile_menu(html, hs + len(header_partial), html.rfind('</body>'))
        if removed:
            r['notes'].append('orphan #mobileMenu removed')
    elif how == 'none':
        html = html[:body_s] + '\n' + header_partial + html[body_s:]
        r['header'] = 'Y+'
        r['notes'].append('no chrome header existed; partial inserted after <body>')
    else:
        r['warn'].append('HEADER NOT REPLACED: ' + how)

    # ----- body: footer -----
    body_e = html.rfind('</body>')
    fs, fe, fhow = detect_footer(html, body_s, body_e)
    if fs is not None:
        html = html[:fs] + footer_partial + html[fe:]
        r['footer'] = 'Y'
        r['notes'].append('footer replaced ' + fhow)
    elif fhow == 'none':
        html = html[:body_e] + footer_partial + '\n' + html[body_e:]
        r['footer'] = 'Y+'
        r['notes'].append('no footer existed; partial inserted before </body>')
    else:
        r['warn'].append('FOOTER NOT REPLACED: ' + fhow)

    # ----- prose -----
    for pat, label in [
        (r'<div class="article-body">', '.article-body'),
        (r'<main class="container">', 'main.container'),
        (r'<article class="article">', 'article.article'),
    ]:
        hits = re.findall(pat, html)
        if len(hits) == 1:
            html = re.sub(pat, pat.replace('">', ' prose">').replace('\\', ''), html, count=1)
            r['prose'] = 'Y'
            r['notes'].append('prose on ' + label)
            break
        if len(hits) > 1:
            r['warn'].append('prose skipped: %d x %s' % (len(hits), label))
            break
    if r['prose'] == 'N':
        if re.search(r'class="article-body"|<article(?=[\s>])|class="container"', html[body_s:]) and rel != 'blog/index.html':
            r['prose'] = 'N?'
            r['notes'].append('prose: article-ish markup but no single clear container; left alone')
        else:
            r['prose'] = 'n/a'

    # ----- legacy menu lines in body scripts -----
    def fix_script(m):
        open_tag, body, close = m.group(1), m.group(2), m.group(3)
        if 'ld+json' in open_tag or not body.strip():
            return m.group(0)
        kept, removed = [], 0
        for line in body.split('\n'):
            if line.strip() in LEGACY_LINES:
                removed += 1
                continue
            kept.append(line)
        if not removed:
            return m.group(0)
        fix_script.removed += removed
        new_body = '\n'.join(kept)
        if not new_body.strip():
            fix_script.dropped += 1
            return ''
        return open_tag + new_body + close
    fix_script.removed = 0
    fix_script.dropped = 0
    body_s = re.search(r'<body[^>]*>', html, re.I).end()
    head_part, body_part = html[:body_s], html[body_s:]
    body_part = re.sub(r'(<script(?:\s[^>]*)?>)(.*?)(</script>)', fix_script, body_part, flags=re.S | re.I)
    if fix_script.removed:
        r['notes'].append('%d legacy menu line(s) removed from body script%s' % (
            fix_script.removed, ' (empty script dropped)' if fix_script.dropped else ''))
    html = head_part + body_part

    # anything still pointing at the old chrome?
    scripts = re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>', body_part, re.S | re.I)
    for sc in scripts:
        if re.search(r"getElementById\('(nav|menuBtn|menuClose|mobileMenu)'\)|#mobileMenu", sc):
            r['warn'].append('a body script still references the old chrome (nav/menuBtn/mobileMenu)')
            break
    if re.search(r'id=["\']mobileMenu["\']', body_part):
        r['warn'].append('an #mobileMenu element survived (hidden by site.css, but check)')
    return html, r


def collect_pages(root):
    out = []
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS and not d.startswith('.')]
        for fn in fns:
            if fn.endswith('.html'):
                out.append(os.path.relpath(os.path.join(dp, fn), root))
    return sorted(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--apply', action='store_true', help='write in place (integrator only). Default: dry run to --out')
    ap.add_argument('--out', default=OUT_DEFAULT, help='dry-run output root (default facelift/out/site)')
    ap.add_argument('--only', action='append', default=[], help='restrict to these relative paths (repeatable)')
    ap.add_argument('--keep-old-fonts', action='store_true', help='leave the old Outfit/DM Sans font links in <head>')
    ap.add_argument('--report', help='also write the result table as Markdown to this path')
    args = ap.parse_args()

    header_partial = load_partial('header.html', HDR_OPEN, HDR_CLOSE)
    footer_partial = load_partial('footer.html', FTR_OPEN, FTR_CLOSE)

    pages = args.only or collect_pages(REPO)
    results, skipped = [], []
    for rel in pages:
        base = os.path.basename(rel)
        if rel in SKIP or (os.sep not in rel and base in SKIP):
            skipped.append((rel, SKIP[rel if rel in SKIP else base]))
            continue
        src = os.path.join(REPO, rel)
        html = read(src)
        new, r = process(rel, html, header_partial, footer_partial, args.keep_old_fonts)
        dest = src if args.apply else os.path.join(args.out, rel)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, 'w', encoding='utf-8') as f:
            f.write(new)
        results.append(r)

    # ----- table -----
    w = max(len(r['page']) for r in results) if results else 10
    hdr = '%-*s  %-6s  %-6s  %-5s  %s' % (w, 'page', 'header', 'footer', 'prose', 'warnings / notes')
    print(hdr)
    print('-' * len(hdr))
    md = ['| page | header | footer | prose | warnings / notes |', '|---|---|---|---|---|']
    clean = 0
    for r in results:
        warn = '; '.join(r['warn'])
        notes = '; '.join(r['notes'])
        flag = ('WARN ' + warn) if warn else notes
        if not r['warn'] and r['header'].startswith('Y') and r['footer'].startswith('Y'):
            clean += 1
        print('%-*s  %-6s  %-6s  %-5s  %s' % (w, r['page'], r['header'], r['footer'], r['prose'], flag))
        md.append('| %s | %s | %s | %s | %s |' % (r['page'], r['header'], r['footer'], r['prose'],
                                               (('**WARN** ' + warn + '. ') if warn else '') + notes))
    print()
    print('%d page(s) written to %s; %d clean, %d with warnings; %d skipped' % (
        len(results), 'their own paths (--apply)' if args.apply else args.out, clean,
        len(results) - clean, len(skipped)))
    for rel, why in skipped:
        print('  skipped %-22s %s' % (rel, why))
    if args.report:
        with open(args.report, 'w', encoding='utf-8') as f:
            f.write('# restyle.py result table\n\n')
            f.write('Legend: Y = replaced, Y+ = inserted (page had none), N = not done, n/a = landing/utility, N? = unclear.\n\n')
            f.write('\n'.join(md) + '\n\n')
            f.write('## Skipped\n\n' + '\n'.join('- `%s`: %s' % s for s in skipped) + '\n')
        print('report written to', args.report)
    return 0


if __name__ == '__main__':
    sys.exit(main())
