"""In-place text correction for the K-manual PDF (PyMuPDF).
Groups lines into paragraphs, replaces matched text, redacts the old text only, re-flows with the same style."""
import pymupdf, re, json, html, collections, os

FONTDIR = os.path.join(os.path.dirname(__file__), 'fonts_sub')
CSS_FONTS = ("@font-face{font-family:nk;src:url(NotoSansCJKkr-Regular.otf);}"
             "@font-face{font-family:nk;font-weight:bold;src:url(NotoSansCJKkr-Bold.otf);}"
             "*{font-family:nk;margin:0;padding:0;}")
ARCH = pymupdf.Archive(FONTDIR)
PUNCT_END = set('.,:;)]」』”’!?%·')

class Joiner:
    def __init__(self, corpus_path):
        txt = open(corpus_path, encoding='utf-8').read()
        self.cnt = collections.Counter(txt.split())
    def sep(self, a_line, b_line):
        if not a_line or not b_line: return ''
        if a_line[-1].isspace() or b_line[0].isspace(): return ''
        a = a_line.split()[-1]; b = b_line.split()[0]
        if a[-1] in PUNCT_END: return ' '
        if re.match(r'[A-Za-z]', a[-1]) and re.match(r'[A-Za-z(]', b[0]): return ' '
        if self.cnt[a + b] > 0: return ''
        if self.cnt[a] >= 2 and self.cnt[b] >= 2: return ' '
        return ''

def page_lines(page):
    out = []
    for b in page.get_text('dict')['blocks']:
        if b['type'] != 0: continue
        for l in b['lines']:
            spans = [s for s in l['spans'] if s['text']]
            if not spans: continue
            if abs(l['dir'][0] - 1) > 0.01: continue  # skip rotated
            out.append(dict(bbox=pymupdf.Rect(l['bbox']), spans=spans))
    return out

def main_size(line):
    return max(s['size'] for s in line['spans'])

def group_lines(lines):
    groups = []
    used = [False] * len(lines)
    order = sorted(range(len(lines)), key=lambda i: (round(lines[i]['bbox'].y0), lines[i]['bbox'].x0))
    for i in order:
        if used[i]: continue
        g = [i]; used[i] = True
        cur = lines[i]
        while True:
            best = None
            for j in order:
                if used[j]: continue
                L = lines[j]
                sz = main_size(cur)
                if abs(main_size(L) - sz) > 0.6: continue
                if abs(L['bbox'].x0 - lines[g[0]]['bbox'].x0) > 3: continue
                gap = L['bbox'].y1 - cur['bbox'].y1
                lim = sz * 1.85 if len(g) == 1 else (lines[g[1]]['bbox'].y1 - lines[g[0]]['bbox'].y1) * 1.15
                if gap <= sz * 0.5 or gap > lim or gap > sz * 1.85: continue
                if best is None or L['bbox'].y0 < lines[best]['bbox'].y0: best = j
            if best is None: break
            g.append(best); used[best] = True; cur = lines[best]
        groups.append(g)
    return groups

def group_runs(lines, g, joiner, body_size):
    """Return list of [text, style] runs and the plain text."""
    runs = []
    prev_text = None
    for k, i in enumerate(g):
        ltxt = ''.join(s['text'] for s in lines[i]['spans'])
        if prev_text is not None:
            sp = joiner.sep(prev_text, ltxt)
            if sp: runs.append([sp, runs[-1][1] if runs else None])
        px1 = None
        for s in lines[i]['spans']:
            if px1 is not None and s['bbox'][0] - px1 > 2.5 and runs and not runs[-1][0].endswith(' ') and not s['text'].startswith(' '):
                runs.append([' ', runs[-1][1]])
            px1 = s['bbox'][2]
            st = dict(size=round(s['size'], 1), bold=('Bold' in s['font'] or (s['flags'] & 16) != 0),
                      color=s['color'], sup=(s['size'] < body_size * 0.82 and s['size'] < 8.0 and body_size > 8.5) or (s['size'] < body_size * 0.9 and re.fullmatch(r'[0-9,–\-]+', s['text'].strip() or 'x') is not None))
            runs.append([s['text'], st])
        prev_text = ltxt
    return runs

def norm_map(text):
    chars, idx = [], []
    for i, c in enumerate(text):
        if c.isspace(): continue
        chars.append(c); idx.append(i)
    return ''.join(chars), idx

def runs_html(runs, body):
    parts = []
    for t, st in runs:
        st = st or body
        t = html.escape(t)
        color = '#%06x' % st['color']
        w = 'bold' if st['bold'] else 'normal'
        if st['sup']:
            parts.append(f'<sup style="font-size:{st["size"]}pt;color:{color};font-weight:{w}">{t}</sup>')
        else:
            parts.append(f'<span style="font-size:{st["size"]}pt;color:{color};font-weight:{w}">{t}</span>')
    return ''.join(parts)

def apply_on_page(page, corrs, joiner, log):
    lines = page_lines(page)
    groups = group_lines(lines)
    gdata = []
    for g in groups:
        body = max(main_size(lines[i]) for i in g)
        runs = group_runs(lines, g, joiner, body)
        gdata.append(dict(g=g, body=body, runs=runs))
    touched = {}
    for c in corrs:
        target = re.sub(r'\s+', '', c['find'])
        hits = []
        for gi, gd in enumerate(gdata):
            text = ''.join(r[0] for r in gd['runs'])
            n, idx = norm_map(text)
            pos = n.find(target)
            while pos >= 0:
                hits.append((gi, pos)); pos = n.find(target, pos + 1)
        occ = c.get('occ', 0)
        if not hits or occ >= len(hits):
            log.append(dict(c, status='NOTFOUND')); continue
        if len(hits) > 1 and 'occ' not in c:
            log.append(dict(c, status=f'MULTI({len(hits)})->first'))
        gi, pos = hits[occ]
        gd = gdata[gi]
        text = ''.join(r[0] for r in gd['runs'])
        n, idx = norm_map(text)
        start = idx[pos]; end = idx[pos + len(target) - 1] + 1
        # split runs at start/end
        new, off, body_style, inserted = [], 0, None, False
        for t, st in gd['runs']:
            a, b = off, off + len(t); off = b
            if st and not st['sup'] and body_style is None and a <= start < b: body_style = st
            if b <= start or a >= end:
                new.append([t, st]); continue
            if a < start: new.append([t[:start - a], st])
            if not inserted:
                new.append(['\x00', None]); inserted = True
            if b > end: new.append([t[end - a:], st])
        if body_style is None:
            body_style = next((st for t, st in gd['runs'] if st and not st['sup']), None)
        rep = []
        for piece in re.split(r'(\[\[[gf]:[^\]]+\]\])', c['replace']):
            m = re.match(r'\[\[([gf]):([^\]]+)\]\]', piece)
            if m:
                rep.append([m.group(2), dict(body_style, sup=True, size=6.2 if m.group(1) == 'g' else 7.0, bold=m.group(1) == 'g')])
            elif piece:
                rep.append([piece, body_style])
        out = []
        for r in new:
            if r[0] == '\x00': out.extend(rep)
            else: out.append(r)
        gd['runs'] = out
        touched[gi] = True
        log.append(dict(c, status='OK'))
    # redraw touched groups
    for gi in touched:
        gd = gdata[gi]; g = gd['g']
        rect = pymupdf.Rect(lines[g[0]]['bbox'])
        for i in g: rect |= lines[i]['bbox']
        for i in g:
            b = lines[i]['bbox']; h = b.height
            page.add_redact_annot(pymupdf.Rect(b.x0 - 0.3, b.y0 + h * 0.3, b.x1 + 0.3, b.y1 - h * 0.3))
        gd['rect'] = rect
    if touched:
        page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE,
                              graphics=pymupdf.PDF_REDACT_LINE_ART_NONE,
                              text=pymupdf.PDF_REDACT_TEXT_REMOVE)
    others = [l['bbox'] for li, l in enumerate(lines)]
    for gi in touched:
        gd = gdata[gi]; g = gd['g']; rect = gd['rect']
        pitch = (lines[g[1]]['bbox'].y1 - lines[g[0]]['bbox'].y1) if len(g) > 1 else gd['body'] * 1.55
        gset = set(g)
        # extend right edge for single lines / short groups
        right = 551.0
        for li, l in enumerate(lines):
            if li in gset: continue
            b = l['bbox']
            if b.y1 > rect.y0 + 1 and b.y0 < rect.y1 - 1 and b.x0 >= rect.x1 - 1:
                right = min(right, b.x0 - 4)
        right = max(right, rect.x1)
        # extend bottom to next obstacle below
        bottom = rect.y1 + pitch * 2
        for li, l in enumerate(lines):
            if li in gset: continue
            b = l['bbox']
            if b.y0 >= rect.y1 - 1 and b.x1 > rect.x0 and b.x0 < right:
                bottom = min(bottom, b.y0 - 1)
        bottom = max(bottom, rect.y1)
        lineh = lines[g[0]]['bbox'].height
        half = max(0.0, (pitch - lineh) / 2)
        box = pymupdf.Rect(rect.x0, rect.y0 - half - 0.3, right, max(bottom, rect.y1 + half + 0.5))
        lh = pitch / gd['body']
        if len(g) == 1:
            lh = 1.3
            box = pymupdf.Rect(rect.x0, rect.y0 - 0.6, right, max(bottom, rect.y1 + 1.0))
        justify = 'justify' if (len(g) > 1 and rect.width > 250) else 'left'
        body = next((st for t, st in gd['runs'] if st and not st['sup']), None)
        htm = (f'<p style="line-height:{lh:.3f};text-align:{justify};font-size:{gd["body"]}pt">'
               + runs_html(gd['runs'], body) + '</p>')
        spare, scale = page.insert_htmlbox(box, htm, css=CSS_FONTS, archive=ARCH, scale_low=0.6)
        if os.environ.get("FIXDBG"): print("DBG", box, len(g), htm[:400])
        log.append(dict(page=page.number + 1, redraw=True, scale=round(scale, 3), spare=round(spare, 1)))
