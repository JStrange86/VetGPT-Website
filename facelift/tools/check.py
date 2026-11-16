#!/usr/bin/env python3
"""check.py - link and sanity checker for a directory of vetgpt.app pages.

    python3 facelift/tools/check.py facelift/out/site --repo . --baseline . --expect /keepers/

Per page it reports:
  - internal hrefs that do not resolve to a file in --repo (and/or the checked dir):
    /x/ -> x.html or x/index.html; /x -> x.html, x/index.html or the file x; vercel.json
    redirect sources count as resolvable; https://vetgpt.app/... is treated as internal
  - relative asset paths (src/href/poster not starting with / or http(s) or # or mailto: etc.)
  - em/en dashes (U+2014, U+2013)
  - never-use words (38-the-story.md section 5)
  - gtag missing, canonical missing, h1 count != 1, <img> without alt
With --baseline <dir>, dashes and never-use words already present in the source page are
reported as PRE-EXISTING (info) and only newly INTRODUCED ones count as errors, since the
restyle does not rewrite copy. Exit code 1 when any page has an error.
"""
import argparse
import json
import os
import re
import sys
from html.parser import HTMLParser
from urllib.parse import urlsplit

SKIP_DIRS = {'facelift', '.git', 'node_modules', '.vercel', '.playwright-mcp'}
ALLOWED_SCHEMES = ('http://', 'https://', '#', 'mailto:', 'tel:', 'sms:', 'data:', 'javascript:', 'vetgpt://', '//')

NEVER = [
    (r'\b(?:your |an? )?AI[- ]vet(?:erinarian)?s?\b(?! tech)', 'AI vet'),
    (r'\bdiagnos(?:e|es|ed|is|ing)\b', 'diagnose/diagnosis'),
    (r'\bin 30 seconds\b|\binstant(?:ly)?\b|\bin a minute\b', 'instant / in 30 seconds'),
    (r'\b24/7\b|\balways[- ]on\b', '24/7 / always on'),
    (r'\bunlimited\b', 'unlimited'),
    (r'\bpowered by (?:Claude|GPT|OpenAI|Anthropic)\b|\bClaude\b|(?<![A-Za-z])GPT-?[0-9o]', 'model name'),
    (r'\bvet[- ]approved\b|\bveterinarian[- ]reviewed\b|\breviewed by a vet\b', 'vet-approved'),
    (r'\blicensed veterinarians\b|\bvideo chat with a vet\b', 'connect with vets'),
    (r'\bremembers your pet\b', 'remembers your pet'),
    (r'Dog (?:&|&amp;|and) Cat Care', 'Dog & Cat Care split'),
    (r'\bChatGPT (?:wrapper|for pets)\b', 'ChatGPT comparison'),
    (r'\baccurate\b|\bguaranteed\b|\bnever wrong\b', 'accuracy claim'),
]
NEVER_HEADLINE = [(r'\bhealth score\b', 'health score as a headline')]


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links, self.assets, self.imgs_no_alt, self.h1 = [], [], 0, 0
        self.text, self.meta, self.heads = [], [], []
        self._skip = 0
        self._in_head_tag = 0
        self._ldjson = False
        self.gtag = False
        self.canonical = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'script':
            src = a.get('src', '')
            if 'googletagmanager.com/gtag/js' in src:
                self.gtag = True
            if (a.get('type') or '') == 'application/ld+json':
                self._ldjson = True
            else:
                self._skip += 1
        elif tag == 'style':
            self._skip += 1
        elif tag == 'link':
            if (a.get('rel') or '') == 'canonical':
                self.canonical = True
            if a.get('href'):
                self.assets.append(('link', a['href'], self.getpos()[0]))
        elif tag == 'a':
            if a.get('href') is not None:
                self.links.append((a['href'], self.getpos()[0]))
        elif tag == 'img':
            if 'alt' not in a:
                self.imgs_no_alt += 1
            if a.get('src'):
                self.assets.append(('img', a['src'], self.getpos()[0]))
        elif tag in ('video', 'source', 'audio', 'iframe'):
            for k in ('src', 'poster'):
                if a.get(k):
                    self.assets.append((tag, a[k], self.getpos()[0]))
        elif tag == 'meta':
            c = a.get('content')
            if c and (a.get('name') in ('description', 'twitter:title', 'twitter:description') or
                      (a.get('property') or '').startswith('og:')):
                self.meta.append(c)
        if tag in ('h1', 'h2'):
            if tag == 'h1':
                self.h1 += 1
            self._in_head_tag += 1

    def handle_endtag(self, tag):
        if tag == 'script':
            if self._ldjson:
                self._ldjson = False
            elif self._skip:
                self._skip -= 1
        elif tag == 'style' and self._skip:
            self._skip -= 1
        elif tag in ('h1', 'h2') and self._in_head_tag:
            self._in_head_tag -= 1

    def handle_data(self, data):
        if self._ldjson:
            self.text.append(data)
            return
        if self._skip:
            return
        self.text.append(data)
        if self._in_head_tag:
            self.heads.append(data)


def load_redirect_patterns(repo):
    pats = []
    try:
        with open(os.path.join(repo, 'vercel.json'), encoding='utf-8') as f:
            v = json.load(f)
        for r in v.get('redirects', []) + v.get('rewrites', []):
            src = r.get('source', '')
            rx = re.sub(r':[A-Za-z0-9_]+', '[^/]+', re.escape(src).replace(r'\:', ':'))
            rx = re.sub(r':[A-Za-z0-9_]+', '[^/]+', rx)
            pats.append(re.compile('^' + rx + '$'))
    except (OSError, ValueError):
        pass
    return pats


def resolves(path, roots, redirect_pats, expect):
    p = urlsplit(path).path or '/'
    if p in expect or p.rstrip('/') + '/' in expect:
        return True
    for pat in redirect_pats:
        if pat.match(p) or pat.match(p.rstrip('/')):
            return True
    cands = []
    if p == '/':
        cands = ['index.html']
    else:
        stem = p.strip('/')
        cands = [stem, stem + '.html', os.path.join(stem, 'index.html')]
        if stem.endswith('.html'):
            cands.append(stem[:-5] + '.html')
    for root in roots:
        for c in cands:
            if os.path.isfile(os.path.join(root, c)):
                return True
    return False


def scan_words(text, rules):
    hits = {}
    for rx, label in rules:
        n = len(re.findall(rx, text, re.I))
        if n:
            hits[label] = n
    return hits


def analyze(path):
    with open(path, encoding='utf-8', errors='replace') as f:
        raw = f.read()
    p = Page()
    p.feed(raw)
    text = ' '.join(p.text + p.meta)
    return raw, p, text


def collect(root):
    out = []
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS and not d.startswith('.')]
        for fn in fns:
            if fn.endswith('.html'):
                out.append(os.path.relpath(os.path.join(dp, fn), root))
    return sorted(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('dir', help='directory of pages to check')
    ap.add_argument('--repo', default='.', help='repo root used to resolve internal links (default .)')
    ap.add_argument('--baseline', help='source dir: classify dashes/never-words as pre-existing vs introduced')
    ap.add_argument('--expect', action='append', default=[], help='paths that are allowed to not exist yet (e.g. /keepers/)')
    ap.add_argument('--quiet', action='store_true', help='only print pages with findings and the summary')
    args = ap.parse_args()

    repo = os.path.abspath(args.repo)
    roots = [repo, os.path.abspath(args.dir)]
    redirect_pats = load_redirect_patterns(repo)
    expect = set(args.expect)
    pages = collect(args.dir)
    total_err = 0
    pages_with_err = 0
    pre_dash = pre_words = 0
    for rel in pages:
        raw, p, text = analyze(os.path.join(args.dir, rel))
        errs, infos = [], []
        # links
        for href, line in p.links:
            h = href.strip()
            if h.startswith('https://vetgpt.app') or h.startswith('http://vetgpt.app'):
                h = urlsplit(h).path or '/'
            if h.startswith('/') and not h.startswith('//'):
                if not resolves(h, roots, redirect_pats, expect):
                    errs.append('unresolved link %s (line %d)' % (href, line))
            elif not h.startswith(ALLOWED_SCHEMES) and h:
                errs.append('relative href %s (line %d)' % (href, line))
        for kind, src, line in p.assets:
            s = src.strip()
            if not s.startswith('/') and not s.startswith(ALLOWED_SCHEMES):
                errs.append('relative %s path %s (line %d)' % (kind, src, line))
            elif s.startswith('/') and not s.startswith('//') and not resolves(s, roots, redirect_pats, expect):
                errs.append('missing asset %s (line %d)' % (src, line))
        # dashes
        dashes = raw.count('—') + raw.count('–')
        words = scan_words(text, NEVER)
        hw = scan_words(' '.join(p.heads), NEVER_HEADLINE)
        words.update(hw)
        if args.baseline:
            bpath = os.path.join(args.baseline, rel)
            if os.path.isfile(bpath):
                braw, bp, btext = analyze(bpath)
                bd = braw.count('—') + braw.count('–')
                bw = scan_words(btext, NEVER)
                bw.update(scan_words(' '.join(bp.heads), NEVER_HEADLINE))
                if dashes > bd:
                    errs.append('INTRODUCED %d em/en dash(es)' % (dashes - bd))
                elif dashes:
                    infos.append('pre-existing em/en dashes: %d' % dashes)
                    pre_dash += 1
                introduced = {k: v - bw.get(k, 0) for k, v in words.items() if v > bw.get(k, 0)}
                if introduced:
                    errs.append('INTRODUCED never-use words: ' + ', '.join('%s x%d' % kv for kv in introduced.items()))
                if words and not introduced:
                    infos.append('pre-existing never-use words: ' + ', '.join('%s x%d' % kv for kv in words.items()))
                    pre_words += 1
            else:
                if dashes:
                    errs.append('%d em/en dash(es) (no baseline page)' % dashes)
                if words:
                    errs.append('never-use words: ' + ', '.join('%s x%d' % kv for kv in words.items()))
        else:
            if dashes:
                errs.append('%d em/en dash(es)' % dashes)
            if words:
                errs.append('never-use words: ' + ', '.join('%s x%d' % kv for kv in words.items()))
        if not p.gtag:
            errs.append('gtag missing')
        if not p.canonical:
            errs.append('canonical missing')
        if p.h1 != 1:
            errs.append('h1 count = %d' % p.h1)
        if p.imgs_no_alt:
            errs.append('%d <img> without alt' % p.imgs_no_alt)
        total_err += len(errs)
        if errs:
            pages_with_err += 1
        if errs or infos or not args.quiet:
            status = 'FAIL' if errs else 'ok'
            print('%s  %s' % (status.ljust(4), rel))
            for e in errs:
                print('      ERROR  ' + e)
            for i in infos:
                print('      info   ' + i)
    print()
    print('%d pages checked, %d with errors (%d errors total); pre-existing dashes on %d page(s), '
          'pre-existing never-use words on %d page(s)' % (len(pages), pages_with_err, total_err, pre_dash, pre_words))
    return 1 if total_err else 0


if __name__ == '__main__':
    sys.exit(main())
