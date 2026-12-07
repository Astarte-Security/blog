#!/usr/bin/env python3
"""Collect every link used on the slides and write the 'Sources' slide (src/85-sources.html)."""
import re, glob, html, os
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
files = sorted(f for f in glob.glob(os.path.join(root, 'src', '[0-9]*.html')) if not f.endswith('85-sources.html'))
seen, groups, order = set(), {}, []
for f in files:
    src = open(f, encoding='utf-8').read()
    for m in re.finditer(r'<section class="slide"[^>]*data-section="([^"]+)"[^>]*>(.*?)</section>', src, flags=re.S):
        sec, body = m.group(1), m.group(2)
        for a in re.finditer(r'<a href="(https?://[^"]+)"[^>]*>(.*?)</a>', body, flags=re.S):
            url, text = a.group(1), re.sub(r'<[^>]+>', '', a.group(2)).strip()
            if url in seen: continue
            seen.add(url)
            if sec not in groups: groups[sec] = []; order.append(sec)
            groups[sec].append((url, text))
def slide(n, total, secs, notes):
    o = [f'<section class="slide" id="sources-{n}" data-section="8 · Wrap-up" data-title="Sources {n} of {total}">',
         '  <div class="stage">', '    <p class="kicker">8 · Wrap-up</p>', f'    <h2>Sources <span class="dim" style="font-size:.6em">{n} of {total}</span></h2>',
         '    <div class="body top" style="margin-top:16px;padding-top:0">', '      <div class="srcs">']
    for sec in secs:
        o.append(f'        <h4>{html.escape(sec)}</h4><ul>')
        for url, text in groups[sec]:
            host = re.sub(r'^www\.', '', re.sub(r'^https?://([^/]+).*', r'\1', url))
            o.append(f'          <li><a href="{url}">{text}</a> <span class="dim">{host}</span></li>')
        o.append('        </ul>')
    o += ['      </div>', '    </div>', '  </div>', '  <aside class="notes">'] + notes + ['  </aside>', '</section>', '']
    return o
# split the sections over two slides, as evenly as the section boundaries allow
half, acc, cut = len(seen) / 2, 0, len(order)
for i, sec in enumerate(order):
    acc += len(groups[sec])
    if acc >= half: cut = i + 1; break
out = slide(1, 2, order[:cut], [
    '    <p class="say">Every link from every slide, in order. Pause here if you want to check my work. Please do.</p>',
    f'    <ul><li>{len(seen)} sources over two slides. Research cut-off: 7 December 2026. If you are watching later, check whether the labs have published details.</li>',
    '    <li>I could not open nsa.gov directly while preparing this. Quotes from the NSA advisory come from the White House PDF, the press release as reprinted, and summaries that agree with each other.</li></ul>'])
out += slide(2, 2, order[cut:], ['    <p class="say">And the second half: perspective, the practical section, and history.</p>'])
open(os.path.join(root, 'src', '85-sources.html'), 'w', encoding='utf-8').write('\n'.join(out))
print(len(seen), 'sources in', len(order), 'sections')
