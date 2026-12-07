#!/usr/bin/env python3
"""Second build step. Reads the joined deck on stdin-like file argument and writes the final page.

1. <x-tweet id="..."> ... </x-tweet>  ->  a tweet card built from data/tweets.json
   (real name, badge, profile picture, date and counts). The text between the tags is what the
   slide shows; every piece of it is checked against the real post text, and a cut must be
   marked with an ellipsis. With no text between the tags, the whole post is shown.
2. <img data-asset="file"> -> the file from assets/ is inlined, so the deck stays one file.
3. The profile pictures that are used are inlined once, as CSS.
"""
import base64, html, json, mimetypes, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = json.load(open(os.path.join(ROOT, 'data', 'tweets.json'), encoding='utf-8'))
USERS, TWEETS = DATA['users'], DATA['tweets']
MONTHS = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
warnings, used_av, used_lb = [], set(), set()

BADGE = ('<svg class="tw-v{c}" viewBox="0 0 24 24" role="img" aria-label="verified account">'
         '<path fill="currentColor" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" d="M12 2.2l2.5 2 3.2-.3.9 3.1 2.8 1.6-1.2 3 1.2 3-2.8 1.6-.9 3.1-3.2-.3-2.5 2-2.5-2-3.2.3-.9-3.1-2.8-1.6 1.2-3-1.2-3 2.8-1.6.9-3.1 3.2.3z"/>'
         '<path fill="none" stroke="#fff" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round" d="M8 12.3l2.8 2.8 5.3-5.9"/></svg>')
ICON = {
    'replies': '<path d="M4 5h16v11h-8.5L7 20.5V16H4z"/>',
    'reposts': '<path d="M4.5 13.5V9A2.5 2.5 0 0 1 7 6.5h9.5m-2.8-3 3 3-3 3M19.5 10.5V15a2.5 2.5 0 0 1-2.5 2.5H7.5m2.8 3-3-3 3-3"/>',
    'likes': '<path d="M12 20.3S4.5 15.8 4.5 10.3A3.9 3.9 0 0 1 12 8.2a3.9 3.9 0 0 1 7.5 2.1c0 5.5-7.5 10-7.5 10z"/>',
    'views': '<path d="M5 20v-8M10 20V5M15 20v-6M20 20V9"/>',
}
LABEL = {'replies': 'replies', 'reposts': 'reposts', 'likes': 'likes', 'views': 'views'}


def data_uri(rel):
    p = os.path.join(ROOT, 'assets', rel)
    mime = mimetypes.guess_type(p)[0] or 'application/octet-stream'
    return f'data:{mime};base64,' + base64.b64encode(open(p, 'rb').read()).decode()


def count(n):
    """41863 -> 41.8K, 16638738 -> 16.6M (cut, not rounded, the way X shows counts)."""
    n = int(n)
    if n < 1000: return str(n)
    for div, unit in ((1_000_000, 'M'), (1000, 'K')):
        if n >= div:
            v = n / div
            s = str(int(v)) if v >= 100 else f'{int(v * 10) / 10:.1f}'.rstrip('0').rstrip('.')
            return s + unit


def day(iso):
    y, m, d = iso[:10].split('-')
    return f'{MONTHS[int(m) - 1]} {int(d)}'


def attrs(s):
    return {m.group(1): html.unescape(m.group(2)) for m in re.finditer(r'([\w-]+)="([^"]*)"', s)}


def norm(s):
    s = re.sub(r'<br\s*/?>|</p>', ' ', s)
    s = html.unescape(re.sub(r'<[^>]+>', '', s))
    for a, b in (('’', "'"), ('‘', "'"), ('“', '"'), ('”', '"'), (' ', ' '), ('‑', '-')):
        s = s.replace(a, b)
    return re.sub(r'\s+', ' ', s).strip()


def check(tid, shown):
    """Every piece of shown text must appear, word for word, in the real post."""
    real = norm(html.escape(TWEETS[tid]['text'], quote=False))
    for piece in re.split(r'\[…\]|…', norm(shown)):
        piece = piece.strip()
        if piece and piece not in real:
            warnings.append(f'  NOT VERBATIM in {tid} (@{TWEETS[tid]["handle"]}): "{piece[:90]}"')


def auto_text(t):
    s = re.sub(r'^(@\w+\s+)+', '', t['text'])
    s = re.sub(r'\s*https?://\S+\s*$', '', s)
    return ''.join('<p>' + html.escape(p, quote=False).replace('\n', '<br>') + '</p>' for p in re.split(r'\n\s*\n', s.strip()))


def header(handle, date, small_av=False):
    u = USERS[handle]
    used_av.add(handle)
    o = '<header>'
    if small_av: o += f'<span class="tw-av{" sq" if u["shape"] else ""}" data-av="{handle}"></span>'
    o += f'<b>{html.escape(u["name"])}</b>'
    if u['badge']: o += BADGE.replace('{c}', ' gold' if u['badge'] == 'gold' else '')
    if u.get('label_img'):
        used_lb.add(handle)
        o += f'<span class="tw-lb" data-lb="{handle}" role="img" aria-label="{html.escape(u["label"])}"></span>'
    o += f'<span class="tw-h">@{handle}{" · " + date if date else ""}</span></header>'
    return o


def row(a, body, parent=False):
    tid = a.get('id')
    t = TWEETS.get(tid) if tid else None
    if tid and not t: sys.exit(f'expand.py: no data for post {tid}')
    handle = t['handle'] if t else a['handle']
    if handle not in USERS: sys.exit(f'expand.py: no data for @{handle}')
    date = a.get('date', day(t['created']) if t else '')
    u = USERS[handle]
    # pieces the slide may put inside the tag
    quote = media = ''
    m = re.search(r'<x-quote([^>]*)>(.*?)</x-quote>', body, flags=re.S)
    if m:
        qa, qb = attrs(m.group(1)), m.group(2).strip()
        qt = TWEETS[qa['id']]
        if qb: check(qa['id'], qb)
        quote = f'<div class="tw-q">{header(qt["handle"], day(qt["created"]), True)}<div class="tw-t">{qb or auto_text(qt)}</div></div>'
        body = body.replace(m.group(0), '')
    m = re.search(r'<x-media([^>]*)>\s*(?:</x-media>)?', body)
    if m:
        ma = attrs(m.group(1))
        media = f'<div class="tw-media"><img src="{data_uri(ma["asset"])}" alt="{html.escape(ma.get("alt", ""))}"></div>'
        body = body.replace(m.group(0), '')
    m = re.search(r'<x-embed>(.*?)</x-embed>', body, flags=re.S)
    if m:  # the post's image, re-typeset as HTML so it stays readable on a slide
        media += f'<div class="tw-media tw-embed">{m.group(1).strip()}</div>'
        body = body.replace(m.group(0), '')
    note = ''
    m = re.search(r'<x-note>(.*?)</x-note>', body, flags=re.S)
    if m:
        nb = m.group(1).strip()
        real = norm(html.escape(t.get('note', ''), quote=False)) if t else ''
        for piece in re.split(r'\[…\]|…', norm(nb)):
            if piece.strip() and piece.strip() not in real:
                warnings.append(f'  NOTE NOT VERBATIM in {tid}: "{piece.strip()[:90]}"')
        note = f'<div class="tw-note"><b>Readers added context</b>{nb}</div>'
        body = body.replace(m.group(0), '')
    body = body.strip()
    if t and body: check(tid, body)
    text = body or (auto_text(t) if t else '')
    o = f'<div class="tw-row{" tw-parent" if parent else ""}"><span class="tw-av{" sq" if u["shape"] else ""}" data-av="{handle}"></span><div class="tw-main">'
    o += header(handle, date)
    reply_to = a['reply-to'] if 'reply-to' in a else (t or {}).get('reply_to', '')
    if reply_to and reply_to != handle and not parent and not a.get('threaded'):
        o += f'<p class="tw-re">Replying to <span>@{reply_to}</span></p>'
    o += f'<div class="tw-t">{text}</div>{media}{quote}{note}'
    stats = a.get('stats', 'replies,reposts,likes,views')
    if stats != 'none':
        parts = []
        for k in stats.split(','):
            v = a.get(k) or (t and t.get(k))
            if v is None or v == '': continue
            v = v if isinstance(v, str) and not v.isdigit() else count(v)
            parts.append(f'<span title="{LABEL[k]}"><svg viewBox="0 0 24 24" aria-hidden="true">{ICON[k]}</svg>{v}</span>')
        if parts: o += '<footer>' + ''.join(parts) + '</footer>'
    return o + '</div></div>'


def tweet(m):
    a, body = attrs(m.group(1)), m.group(2)
    keep = []  # stamps and captions stay at card level
    for pat in (r'<span class="stamp[^"]*"[^>]*>.*?</span>', r'<figcaption[^>]*>.*?</figcaption>'):
        for k in re.finditer(pat, body, flags=re.S):
            keep.append(k.group(0)); body = body.replace(k.group(0), '')
    rows = ''
    p = re.search(r'<x-parent([^>]*)>(.*?)</x-parent>', body, flags=re.S)
    if p:
        pa = attrs(p.group(1)); pa.setdefault('stats', 'none')
        rows += row(pa, p.group(2), parent=True)
        body = body.replace(p.group(0), '')
        a['threaded'] = '1'
    rows += row(a, body)
    extra = ''.join(f' {k}="{html.escape(v)}"' for k, v in a.items() if k in ('style', 'data-step'))
    cls = ('tw ' + a.get('class', '')).strip()
    return f'<figure class="{cls}"{extra}>{rows}{"".join(keep)}</figure>'


def main(src, dst):
    page = open(src, encoding='utf-8').read()
    page, n = re.subn(r'<x-tweet([^>]*)>(.*?)</x-tweet>', tweet, page, flags=re.S)
    def asset(m):
        return m.group(0).replace(m.group(1), f'src="{data_uri(m.group(2))}"')
    page, k = re.subn(r'<img[^>]*?(data-asset="([^"]+)")[^>]*>', asset, page)
    css = ['<style id="tw-pics">']
    for h in sorted(used_av): css.append(f'[data-av="{h}"]{{background-image:url({data_uri(USERS[h]["av"])})}}')
    for h in sorted(used_lb): css.append(f'[data-lb="{h}"]{{background-image:url({data_uri(USERS[h]["label_img"])})}}')
    css.append('</style>')
    page = page.replace('</head>', '\n'.join(css) + '\n</head>', 1)
    open(dst, 'w', encoding='utf-8').write(page)
    print(f'{n} tweet cards, {k} inlined images, {len(used_av)} profile pictures')
    if warnings:
        print('QUOTE CHECK FAILED:'); print('\n'.join(warnings)); sys.exit(1)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
