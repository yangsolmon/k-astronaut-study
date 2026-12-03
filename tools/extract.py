"""K-우주인 매뉴얼 개정판 PDF -> 학습 사이트 데이터(docs/data, docs/img).
사용: python -I tools/extract.py <개정판.pdf> [시작장-끝장 인덱스 제한, 예 0-3]
"""
import sys, os, re, json, html, glob, io, collections
import pymupdf
from PIL import Image, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fixer  # Joiner

ROOT = os.path.dirname(HERE)
DOCS = os.path.join(os.path.dirname(ROOT), 'k-astronaut-study-private')  # 평문(로컬 전용)
SRC = os.path.join(HERE, 'src')
PDF = sys.argv[1]
LIMIT = sys.argv[2] if len(sys.argv) > 2 else None

doc = pymupdf.open(PDF)
joiner = fixer.Joiner(os.path.join(SRC, 'text.txt'))
H = html.escape
PUA_DIGITS = {0xF6B1 + i: str(i) for i in range(10)}  # 일부 글꼴의 숫자 글리프가 사용자 영역 코드로 추출됨
NOIMG = pymupdf.TEXTFLAGS_DICT & ~pymupdf.TEXT_PRESERVE_IMAGES

def rgb(c): return c
def isbold(s): return 'Bold' in s['font'] or bool(s['flags'] & 16)
def near(a, b, t=0.15): return abs(a - b) <= t

# ---------------- chapters from TOC ----------------
toc = doc.get_toc()
L1 = [(t[1], t[2] - 1) for t in toc if t[0] == 1]
plates_at = {}
for t in toc:
    if t[0] == 2 and '도판과 최근 동향' in t[1]:
        plates_at[t[1].replace(' 도판과 최근 동향', '')] = t[2] - 1
chapters = []
# 머리말 (index 4..first chapter-1)
first = next(p for title, p in L1 if title.startswith('1장'))
chapters.append(dict(id='c00', key='머리말', title='머리말', start=4, end=first - 1))
for i, (title, p) in enumerate(L1):
    if title == '표지': continue
    end = (L1[i + 1][1] - 1) if i + 1 < len(L1) else doc.page_count - 1
    m = re.match(r'(\d+)장\s*(.*)', title)
    if m:
        cid, key, short = 'c%02d' % int(m.group(1)), m.group(1), m.group(2)
    else:
        m = re.match(r'부록 ([A-G])\s*(.*)', title)
        cid, key, short = 'a' + m.group(1), '부록 ' + m.group(1), m.group(2)
    pk = key + '장' if key.isdigit() else key
    ps = plates_at.get(pk)
    c = dict(id=cid, key=key, title=title, short=short, start=p, end=end)
    if ps is not None:
        c['plate_start'] = ps
    if cid == 'aG':
        g3 = next((t[2] - 1 for t in toc if t[1].startswith('G.3')), None)
        c['end'] = (g3 - 1) if g3 else end
    chapters.append(c)

def printed_back(pn, lo):
    for p in range(pn, lo - 1, -1):
        v = printed(p)
        if v: return v
    return None

def printed(pn):
    pg = doc[pn]
    for b in pg.get_text('dict', flags=NOIMG)['blocks']:
        for l in b.get('lines', []):
            t = ''.join(s['text'] for s in l['spans']).strip()
            if l['bbox'][1] > 800 and re.fullmatch(r'\d+', t): return int(t)
    return None

# ---------------- line classification ----------------
MARK = re.compile(r'^(•|·|–|-|\d{1,2}[.)]|[①-⑳]|[가-하][.)])$')
C_NAVY, C_BODY, C_CO, C_CAP = 0x12305c, 0x121726, 0x404a59, 0x1f2938

def classify(l, mode):
    sp = [s for s in l['spans'] if s['text'].strip()]
    if not sp: return 'skip'
    s0 = sp[0]
    sz = max(s['size'] for s in sp)
    t = ''.join(s['text'] for s in l['spans']).strip()
    x0, y0, y1 = l['bbox'][0], l['bbox'][1], l['bbox'][3]
    b, col = isbold(s0), s0['color']
    if y1 < 32: return 'skip'
    if y0 > 800 and near(sz, 8.5, .3): return 'skip'
    if sz >= 15.5 and b: return 'chtitle'
    if near(sz, 12.0, .25) and b and re.match(r'(제\s*\d+\s*부|참고편)', t): return 'part'
    if near(sz, 13.0, .25) and b and t == '참고문헌': return 'refhead'
    if mode == 'ref':
        if near(sz, 7.8) and b and col == C_NAVY and x0 < 74: return 'rnum'
        if near(sz, 7.8) and b and col == C_CAP: return 'rtitle'
        if near(sz, 6.6) and b and t in ('요지', '인용'): return 'rlab'
        if near(sz, 7.8) and not b: return 'rsum'
        if near(sz, 7.2) and col == C_CAP: return 'ren'
        if near(sz, 7.2): return 'rko'
        if near(sz, 7.0) and y0 > 560: return 'fn'
        return 'skip'
    if near(sz, 11.5, .25) and b and col == C_NAVY and x0 < 62: return 'h2'
    if near(sz, 10.0) and b and col == 0x124073 and x0 < 50: return 'h3'
    if near(sz, 9.1, .08) and b and col == C_NAVY: return 'q'
    if near(sz, 8.8) and b and t == '이 장에서 답하는 질문': return 'cqhead'
    if near(sz, 8.8) and col == C_CAP and x0 >= 55 and mode == 'cq': return 'cq'
    if near(sz, 8.6, .12) and b and col == 0x124073 and x0 < 62: return 'boxh'
    if 6.0 <= sz <= 7.78 and 56 <= x0 <= 72 and col in (C_NAVY, C_CO): return 'co'
    if near(sz, 7.6, .08) and x0 < 50 and (t.startswith('그림') or mode == 'figcap') and col == C_CAP: return 'figcap'
    if near(sz, 8.4, .1) and b and t.startswith('표 ') and x0 < 50: return 'tabcap'
    if near(sz, 7.0, .1) and col == 0x6b7280 and t.startswith('자료'): return 'src'
    if near(sz, 7.0, .1) and y0 > 560 and x0 < 62 and col in (C_NAVY, C_CAP): return 'fn'
    if 7.3 <= sz <= 9.35 and x0 < 47.5 and col == C_BODY: return 'p'
    if (near(sz, 9.2, .12) or near(sz, 8.8)) and 48 <= x0 <= 75 and col == C_BODY: return 'li'
    return 'vis'

# ---------------- html of a line ----------------
def line_html(l, bold_ok=True):
    sp = [s for s in l['spans'] if s['text']]
    body = max(s['size'] for s in sp)
    out = []
    px1 = None
    for s in sp:
        txt = s['text']
        if px1 is not None and s['bbox'][0] - px1 > 2.5 and out and not txt.startswith(' '):
            out.append(' ')
        px1 = s['bbox'][2]
        e = H(txt)
        if s['size'] < body * 0.82 and txt.strip():
            out.append('<sup>%s</sup>' % e.strip())
        elif bold_ok and isbold(s) and txt.strip():
            out.append('<b>%s</b>' % e)
        else:
            out.append(e)
    h = ''.join(out)
    return re.sub(r'</b><b>', '', h)

def line_text(l):
    return ''.join(s['text'] for s in l['spans'])

def strip_tags(h): return html.unescape(re.sub(r'<[^>]+>', '', h))

def join_html(a_h, b_h):
    a, b = strip_tags(a_h), strip_tags(b_h)
    return a_h + joiner.sep(a.rstrip(), b.lstrip()) + b_h.lstrip()

# ---------------- region rendering ----------------
def trim(img):
    bg = Image.new(img.mode, img.size, (255, 255, 255))
    diff = ImageChops.difference(img, bg).convert('L').point(lambda v: 255 if v > 12 else 0)
    bb = diff.getbbox()
    if not bb: return None
    pad = 8
    return img.crop((max(0, bb[0] - pad), max(0, bb[1] - pad), min(img.width, bb[2] + pad), min(img.height, bb[3] + pad)))

def render(pn, rect, path, dpi=170, maxw=None):
    pix = doc[pn].get_pixmap(clip=rect, dpi=dpi, alpha=False)
    img = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
    img = trim(img)
    if img is None: return None
    if maxw and img.width > maxw:
        img = img.resize((maxw, round(img.height * maxw / img.width)), Image.LANCZOS)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path, 'WEBP', quality=82, method=5)
    return img.size

# ---------------- manifests (plate credits) ----------------
manifest = []
for f in sorted(glob.glob(os.path.join(SRC, 'imgs', '*.json'))):
    manifest += json.load(open(f, encoding='utf-8'))
def nk(t): return re.sub(r'[\s‑‐\-–·.,()]', '', t)[:22]
man_by = {}
for m in manifest:
    man_by.setdefault(nk(m.get('caption_ko', '')), m)

# addenda (최근 동향)
addenda = json.load(open(os.path.join(SRC, 'addenda_base.json'), encoding='utf-8'))
for f in sorted(glob.glob(os.path.join(SRC, 'fc', 'fc*.json'))):
    for x in json.load(open(f, encoding='utf-8')):
        a = (x.get('addendum') or '').strip()
        if a: addenda.setdefault(re.sub(r'장$', '', x['chapter']), []).append(a)

# ---------------- page parsing ----------------
def page_lines(pg):
    out = []
    for b in pg.get_text('dict', flags=NOIMG)['blocks']:
        for l in b.get('lines', []):
            if abs(l['dir'][0] - 1) > 0.01: continue
            if not line_text(l).strip(): continue
            for sp_ in l['spans']: sp_['text'] = sp_['text'].translate(PUA_DIGITS)
            out.append(l)
    out.sort(key=lambda l: (round(l['bbox'][1]), l['bbox'][0]))
    return out

def visuals(pg, flow_rects):
    rs = []
    for im in pg.get_image_info():
        r = pymupdf.Rect(im['bbox'])
        if r.width > 8 and r.height > 8 and r.y0 > 30 and r.y1 < 805: rs.append(r)
    for dr in pg.get_drawings():
        r = dr['rect']
        if r.width < 3.5 or r.height < 3.5 or r.width * r.height < 150: continue
        if r.y1 < 30 or r.y0 > 805: continue
        if r.width > 540 and r.height > 700: continue
        if any((r & f).get_area() > 0.5 * f.get_area() for f in flow_rects): continue
        rs.append(r)
    return rs

class Ch:
    def __init__(self, c):
        self.c = c; self.blocks = []; self.notes = []; self.refs = []; self.cq = []
        self.part = None; self.nfig = 0; self.mode = None; self.pages = []

def add_block(ch, blk):
    ch.blocks.append(blk)

TERM = '.?!:”"’)」』'

def parse_body_page(ch, pn):
    pg = doc[pn]
    lines = page_lines(pg)
    cls = []
    mode = ch.mode
    for l in lines:
        k = classify(l, mode)
        if k == 'refhead': mode = 'ref'
        elif k == 'cqhead': mode = 'cq'
        elif mode == 'cq' and k not in ('cq', 'cqhead', 'part', 'chtitle', 'skip') and not (MARK.match(line_text(l).strip())):
            if k != 'vis': mode = None
        if k == 'figcap': mode2 = 'figcap'
        cls.append(k)
    # second pass: figure caption continuation
    for i, l in enumerate(lines):
        if cls[i] == 'vis' and i > 0 and cls[i - 1] == 'figcap':
            s0 = [s for s in l['spans'] if s['text'].strip()][0]
            if near(s0['size'], 7.6, .08) and l['bbox'][0] < 50: cls[i] = 'figcap'
    # li without marker must continue a previous list line, otherwise it is figure text
    marks = [l['bbox'][1] for l, k in zip(lines, cls) if k == 'li' and MARK.match(line_text(l).strip())]
    prev = None
    box_x = None
    for i, l in enumerate(lines):
        k = cls[i]
        if k in ('vis', 'skip'): continue
        if k == 'boxh':
            box_x = l['bbox'][0]; prev = (l, k); continue
        if box_x is not None and k in ('li', 'p') and abs(l['bbox'][0] - box_x) < 3.5:
            cls[i] = 'boxl'; prev = (l, 'boxl'); continue
        box_x = None
        if k == 'li' and not MARK.match(line_text(l).strip()):
            has_m = any(abs(m - l['bbox'][1]) < 4 for m in marks)
            cont = prev is not None and prev[1] == 'li' and abs(prev[0]['bbox'][0] - l['bbox'][0]) < 4 and 0 < l['bbox'][1] - prev[0]['bbox'][1] <= 18.5
            first_cont = prev is None and ch.blocks and ch.blocks[-1]['t'] == 'li' and abs(ch.blocks[-1].get('x', 0) - l['bbox'][0]) < 4
            if not (has_m or cont or first_cont):
                cls[i] = 'vis'; continue
        if not (k == 'li' and MARK.match(line_text(l).strip())):
            prev = (l, cls[i])
    # cq markers
    flow = [(l, k) for l, k in zip(lines, cls) if k not in ('vis', 'skip')]
    flow_rects = [pymupdf.Rect(l['bbox']) for l, k in flow]
    vis_rects = [pymupdf.Rect(l['bbox']) for l, k in zip(lines, cls) if k == 'vis'] + visuals(pg, flow_rects)
    vis_text = [(pymupdf.Rect(l['bbox']), line_text(l)) for l, k in zip(lines, cls) if k == 'vis']
    # gaps
    ys = sorted(flow, key=lambda f: f[0]['bbox'][1])
    bounds = [32.0] + [None] * 0
    events = []
    edges = [(30.0, 30.0)] + [(f[0]['bbox'][1], f[0]['bbox'][3]) for f in ys] + [(806.0, 806.0)]
    used = set()
    for a, b in zip(edges, edges[1:]):
        top, bot = a[1], b[0]
        if bot - top < 6: continue
        inside = []
        for i, r in enumerate(vis_rects):
            if i in used: continue
            ov = min(r.y1, bot) - max(r.y0, top)
            if ov > 0.6 * max(r.height, 1):
                inside.append(i)
        if not inside: continue
        u = pymupdf.Rect(vis_rects[inside[0]])
        for i in inside: u |= vis_rects[i]; used.add(i)
        if u.width * u.height < 250: continue
        u = pymupdf.Rect(max(36, u.x0 - 4), max(30, u.y0 - 4), min(560, u.x1 + 4), min(806, u.y1 + 4))
        txt = ' '.join(t for r, t in vis_text if r.intersects(u))
        events.append((u.y0, 'region', u, txt))
    for l, k in flow:
        events.append((l['bbox'][1], 'line', l, k))
    events.sort(key=lambda e: (e[0], 0 if e[1] == 'line' else 1, (e[2]['bbox'][0] if e[1] == 'line' else 0)))

    first_on_page = True
    pending_marker = None
    for ev in events:
        if ev[1] == 'region':
            ch.nfig += 1
            name = '%s-%03d.webp' % (ch.c['id'], ch.nfig)
            size = render(pn, ev[2], os.path.join(DOCS, 'img', 'fig', name), maxw=1400)
            if size:
                add_block(ch, dict(t='img', src='img/fig/' + name, w=size[0], h=size[1], alt=re.sub(r'\s+', ' ', ev[3])[:400], pg=pn))
            first_on_page = False
            continue
        l, k = ev[2], ev[3]
        t = line_text(l).strip()
        x0 = l['bbox'][0]
        if k == 'part':
            ch.part = t; continue
        if k == 'chtitle':
            continue
        if k == 'refhead':
            ch.mode = 'ref'; continue
        if k == 'cqhead':
            ch.mode = 'cq'; continue
        if ch.mode == 'cq' and k != 'cq' and not MARK.match(t):
            ch.mode = None
        if ch.mode == 'cq':
            if MARK.match(t): pending_marker = l['bbox'][1]; continue
            if k == 'cq':
                if pending_marker is not None and abs(pending_marker - l['bbox'][1]) < 4 or not ch.cq:
                    ch.cq.append(t)
                else:
                    ch.cq[-1] = ch.cq[-1] + joiner.sep(ch.cq[-1], t) + t
                pending_marker = None
                continue
        if k in ('rnum', 'rtitle', 'rlab', 'rsum', 'ren', 'rko'):
            parse_ref_line(ch, k, l, t); continue
        if k == 'fn':
            parse_fn(ch, l, t); continue
        if k == 'boxh':
            add_block(ch, dict(t='box', ti=t, h=''))
            first_on_page = False; continue
        if k == 'boxl':
            last = ch.blocks[-1]
            if last['t'] == 'box':
                last['h'] = join_html(last['h'], line_html(l)) if last['h'] else line_html(l)
            continue
        if k in ('h2', 'h3', 'q'):
            add_block(ch, dict(t=k, x=re.sub(r'\s+', ' ', t)))
            first_on_page = False; continue
        if k in ('figcap', 'tabcap'):
            last = ch.blocks[-1] if ch.blocks else None
            kind = 'fig' if k == 'figcap' else 'tab'
            if last and last['t'] == 'cap' and last['k'] == kind and not re.match(r'(그림|표)\s', t):
                last['h'] = join_html(last['h'], line_html(l))
            else:
                add_block(ch, dict(t='cap', k=kind, h=line_html(l)))
            first_on_page = False; continue
        if k == 'src':
            last = ch.blocks[-1] if ch.blocks else None
            add_block(ch, dict(t='src', x=t)); continue
        if k == 'co':
            sp = [s for s in l['spans'] if s['text'].strip()]
            starts = isbold(sp[0]) and sp[0]['color'] == C_NAVY
            last = ch.blocks[-1] if ch.blocks else None
            if starts:
                title = ''
                rest = []
                for s in l['spans']:
                    if not rest and isbold(s) and s['color'] == C_NAVY: title += s['text']
                    else: rest.append(s)
                body = ''.join(H(s['text']) if not (s['size'] < 6.5) else '<sup>%s</sup>' % H(s['text'].strip()) for s in rest)
                add_block(ch, dict(t='co', ti=title.strip(), h=body.strip()))
            elif last and last['t'] == 'co':
                last['h'] = join_html(last['h'], line_html(l, bold_ok=False))
            else:
                add_block(ch, dict(t='co', ti='', h=line_html(l, bold_ok=False)))
            first_on_page = False; continue
        if k == 'li' and MARK.match(t):
            pending_marker = (l['bbox'][1], t); continue
        if k == 'li':
            last = ch.blocks[-1] if ch.blocks else None
            has_m = pending_marker is not None and abs(pending_marker[0] - l['bbox'][1]) < 4
            if has_m:
                add_block(ch, dict(t='li', m=pending_marker[1], h=line_html(l), x=round(x0)))
            elif last and last['t'] == 'li' and abs(last.get('x', 0) - x0) < 4:
                last['h'] = join_html(last['h'], line_html(l))
            else:
                add_block(ch, dict(t='li', m='', h=line_html(l), x=round(x0)))
            pending_marker = None
            first_on_page = False; continue
        if k == 'p':
            last = ch.blocks[-1] if ch.blocks else None
            h = line_html(l)
            if last and last['t'] == 'p' and (not first_on_page and (l['bbox'][1] - last['_y'] <= 18.0) and last['_pn'] == pn
                                              or first_on_page and last['_pn'] == pn - 1 and strip_tags(last['h']).rstrip()[-1:] not in TERM):
                last['h'] = join_html(last['h'], h)
            elif last and last['t'] == 'li' and first_on_page and last.get('_pn') == pn - 1 and strip_tags(last['h']).rstrip()[-1:] not in TERM:
                last['h'] = join_html(last['h'], h)
            else:
                add_block(ch, dict(t='p', h=h))
            ch.blocks[-1]['_y'] = l['bbox'][1]; ch.blocks[-1]['_pn'] = pn
            first_on_page = False; continue
    for b in ch.blocks:
        if b['t'] == 'li': b['_pn'] = b.get('_pn', pn)

def parse_fn(ch, l, t):
    sp = [s for s in l['spans'] if s['text'].strip()]
    if re.fullmatch(r'\d{1,3}\.', t):
        ch.notes.append(dict(n=t.rstrip('.'), x=''))
        return
    if not ch.notes:
        ch.notes.append(dict(n='', x=''))
    n = ch.notes[-1]
    n['x'] = (n['x'] + joiner.sep(n['x'], t) + t) if n['x'] else t

def parse_ref_line(ch, k, l, t):
    if k == 'rnum':
        ch.refs.append(dict(n=t, title='', sum='', en='', ko='')); ch._rstate = 'title'; return
    if not ch.refs: ch.refs.append(dict(n='', title='', sum='', en='', ko=''))
    r = ch.refs[-1]
    def app(key, txt, eng=False):
        if not r[key]: r[key] = txt
        else: r[key] += (' ' if eng else joiner.sep(r[key], txt)) + txt
    if k == 'rtitle':
        if r['title'] and re.search(r'[A-Za-z0-9/._-]$', r['title']) and re.match(r'[A-Za-z0-9]', t) and ('http' in r['title'] or 'doi' in r['title'].lower()):
            r['title'] += t
        else:
            app('title', t, eng=True)
        return
    if k == 'rlab':
        ch._rstate = 'sum' if t == '요지' else 'quote'; return
    if k == 'rsum': app('sum', t); return
    if k == 'ren': app('en', t, eng=True); return
    if k == 'rko': app('ko', t); return

def parse_plates(ch, p0, p1, plates):
    pending = None
    for pn in range(p0, p1 + 1):
        pg = doc[pn]
        ims = [pymupdf.Rect(i['bbox']) for i in pg.get_image_info() if i['bbox'][3] - i['bbox'][1] > 40]
        lines = page_lines(pg)
        caps = []
        for l in lines:
            t = line_text(l).strip()
            sp = [s for s in l['spans'] if s['text'].strip()]
            s0 = sp[0]
            if t.startswith('도판') and isbold(s0):
                caps.append(dict(y=l['bbox'][1], cap=t, cr=''))
            elif caps and near(s0['size'], 8.0, .15) and not t.startswith('자료') and not caps[-1]['cr']:
                caps[-1]['cap'] += joiner.sep(caps[-1]['cap'], t) + t
            elif caps and near(s0['size'], 7.0, .15) and l['bbox'][1] > caps[-1]['y']:
                caps[-1]['cr'] += ('' if (caps[-1]['cr'] and re.search(r'[A-Za-z0-9_/\-‑.]$', caps[-1]['cr']) and re.match(r'[A-Za-z0-9_]', t) and 'http' in caps[-1]['cr'].split('·')[-1]) else (' ' if caps[-1]['cr'] else '')) + t
        for c in caps:
            above = [r for r in ims if r.y1 <= c['y'] + 2]
            if above:
                r = max(above, key=lambda r: r.y1); ims.remove(r); rpn = pn
            elif pending:
                r, rpn = pending; pending = None
            else:
                continue
            m = re.match(r'도판\s*([\d‑\-A-Z가-힣]+)\.\s*(.*)', c['cap'])
            num, cap = (m.group(1), m.group(2)) if m else ('', c['cap'])
            name = '%s-p%02d.webp' % (ch.c['id'], len(plates) + 1)
            pw = r.width
            dpi = int(min(300, max(96, 1200 / pw * 72)))
            size = render(rpn, r, os.path.join(DOCS, 'img', 'plate', name), dpi=dpi, maxw=1200)
            mm = man_by.get(nk(cap))
            ent = dict(n=num.replace('‑', '-'), cap=cap, src='img/plate/' + name, w=size[0] if size else 0, h=size[1] if size else 0)
            if mm:
                ent.update(credit=mm.get('credit', ''), lic=mm.get('license', ''), st=mm.get('source_title', ''), url=mm.get('source_url', ''), kind=mm.get('kind', ''))
            else:
                cr = re.sub(r'^자료:\s*', '', c['cr'])
                urlm = re.search(r'https?://\S+', cr)
                ent.update(credit=cr.split(' · ')[0] if cr else '', lic='', st='', url=urlm.group(0) if urlm else '', raw=cr, kind='figure')
            plates.append(ent)
        left = [r for r in ims if r.y0 > 40]
        if left: pending = (max(left, key=lambda r: r.y1), pn)

# ---------------- appendix G ----------------
SRCPDF = None
_sp = os.path.join(os.path.dirname(os.path.abspath(PDF)), 'K-우주인_매뉴얼_우주의학_보완판.pdf')
if os.path.exists(_sp): SRCPDF = pymupdf.open(_sp)

def build_g():
    items = json.load(open(os.path.join(SRC, 'items.json'), encoding='utf-8'))
    corr = json.load(open(os.path.join(SRC, 'corr_base.json'), encoding='utf-8'))
    rows = []
    for c in corr:
        it = items[c['id'] - 1]
        m = re.match(r'\[보완판 #\d+ · (\S+)\]\s*(.*)', it['content'], re.S)
        rows.append(dict(spage=c['page'], find=c['find'], rep=c['replace'], type=m.group(1) if m else '보완', reason=(m.group(2) if m else it['content']).strip(), sources=[]))
    over = {'4월 1일 발사(목표일 그대로 발사)': '4월 1일 발사'}
    for f in sorted(glob.glob(os.path.join(SRC, 'fc', 'fc*.json'))):
        for x in json.load(open(f, encoding='utf-8')):
            rows.append(dict(spage=x['page'], find=x['find'], rep=over.get(x['replace'], x['replace']), type=x['type'], reason=x['reason'], sources=x.get('sources', [])))
    texts = [re.sub(r'\s', '', doc[i].get_text()) for i in range(doc.page_count)]
    pch = {}
    for c in chapters:
        for p in range(c['start'], c['end'] + 1): pch[p] = c
    out = []
    for r in rows:
        r['rep'] = re.sub(r'\[\[[gf]:([^\]]+)\]\]', r'\1', r['rep'])
        full = re.sub(r'\s', '', r['rep'])
        hit = None
        for n in (24, 16, 10):
            key = full[:n]
            if len(key) < 4: break
            hs = [i for i, t in enumerate(texts[:chapters[-1]['start']]) if key in t]
            if len(hs) == 1 or (hs and n == 10):
                hit = hs[0]; break
            if len(hs) > 1:
                hit = hs[0]; break
        c = pch.get(hit) if hit is not None else None
        pg_no = printed(hit) if hit is not None else None
        if c is None and SRCPDF is not None:
            sp = r['spage'] - 1
            stoc = [(t[1], t[2] - 1) for t in SRCPDF.get_toc() if t[0] == 1 and t[2] - 1 <= sp]
            if stoc:
                m = re.match(r'(\d+)장|부록 ([A-F])', stoc[-1][0])
                if m:
                    cid = 'c%02d' % int(m.group(1)) if m.group(1) else 'a' + m.group(2)
                    c = next((x for x in chapters if x['id'] == cid), None)
            for b in SRCPDF[sp].get_text('dict', flags=NOIMG)['blocks']:
                for l in b.get('lines', []):
                    t = line_text(l).strip()
                    if l['bbox'][1] > 800 and re.fullmatch(r'\d+', t): pg_no = int(t)
        r.update(ch=c['id'] if c else '', chname=(c['key'] + ('장' if c['key'].isdigit() else '')) if c else '', page=pg_no)
        out.append(r)
    order = {c['id']: i for i, c in enumerate(chapters)}
    out.sort(key=lambda r: (order.get(r['ch'], 999), r['page'] or 0))
    return out

# ---------------- main ----------------
def main():
    sel = chapters
    if LIMIT:
        a, b = map(int, LIMIT.split('-')); sel = chapters[a:b + 1]
    os.makedirs(os.path.join(DOCS, 'data', 'ch'), exist_ok=True)
    index = []
    search = []
    cards = []
    part = None
    for c in sel:
        ch = Ch(c)
        body_end = c.get('plate_start', c['end'] + 1) - 1
        if c['id'] == 'aG':
            body_end = c['start'] - 1  # G는 데이터에서 생성
        for pn in range(c['start'], body_end + 1):
            parse_body_page(ch, pn)
        plates = []
        if 'plate_start' in c:
            parse_plates(ch, c['plate_start'], c['end'], plates)
        if ch.part: part = ch.part
        for b in ch.blocks:
            b.pop('_y', None); b.pop('_pn', None); b.pop('x', None) if b['t'] == 'li' else None
        trends = addenda.get(c['key'], [])
        data = dict(id=c['id'], key=c['key'], title=c['title'], short=c.get('short', c['title']), part=part,
                    pages=[printed(c['start']), printed_back(body_end, c['start']) if body_end >= c['start'] else None],
                    cq=ch.cq, blocks=ch.blocks, notes=ch.notes, refs=ch.refs, plates=plates, trends=trends)
        if c['id'] == 'aG':
            data['fixes'] = build_g()
        json.dump(data, open(os.path.join(DOCS, 'data', 'ch', c['id'] + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        secs = [b['x'] for b in ch.blocks if b['t'] == 'h2']
        index.append(dict(id=c['id'], key=c['key'], title=c['title'], short=c.get('short', c['title']), part=part,
                          pages=data['pages'], secs=secs, nq=sum(1 for b in ch.blocks if b['t'] == 'q'),
                          nco=sum(1 for b in ch.blocks if b['t'] == 'co'), nimg=sum(1 for b in ch.blocks if b['t'] == 'img'),
                          nplate=len(plates), nref=len(ch.refs), nnote=len(ch.notes), ntrend=len(trends)))
        # search + cards
        for i, b in enumerate(ch.blocks):
            if b['t'] in ('p', 'li', 'co', 'cap'):
                tx = strip_tags(b.get('h', ''));
                if b['t'] == 'co': tx = b['ti'] + ' ' + tx
                search.append([c['id'], i, tx])
            elif b['t'] in ('h2', 'h3', 'q', 'src'):
                search.append([c['id'], i, b['x']])
            elif b['t'] == 'img' and b.get('alt'):
                search.append([c['id'], i, b['alt'], 1])
        for j, r in enumerate(ch.refs):
            search.append([c['id'], 'r%d' % j, ' '.join([r['title'], r['sum'], r['ko']])])
        for j, p in enumerate(plates):
            search.append([c['id'], 'p%d' % j, p['cap']])
        # q-cards: question + following content until next heading
        for i, b in enumerate(ch.blocks):
            if b['t'] == 'q':
                ans = []
                for nb in ch.blocks[i + 1:]:
                    if nb['t'] in ('q', 'h2', 'h3'): break
                    if nb['t'] in ('p', 'li'): ans.append(nb['h'] if nb['t'] == 'p' else '• ' + nb['h'])
                    if sum(len(strip_tags(a)) for a in ans) > 650: break
                if ans:
                    cards.append(dict(id='%s-q%d' % (c['id'], i), ch=c['id'], k='q', f=b['x'], b=ans, at=i))
            if b['t'] == 'co' and b['ti'] and len(strip_tags(b['h'])) > 20:
                cards.append(dict(id='%s-c%d' % (c['id'], i), ch=c['id'], k='co', f=b['ti'], b=[b['h']], at=i))
        for j, n in enumerate(ch.notes):
            m = re.match(r'([^:：]{1,40})[:：]\s*(.+)', n['x'])
            if m and len(m.group(2)) > 8:
                cards.append(dict(id='%s-n%d' % (c['id'], j), ch=c['id'], k='term', f=m.group(1).strip(), b=[H(m.group(2).strip())], at='n%s' % n['n']))
        print(c['id'], 'blocks', len(ch.blocks), 'img', ch.nfig, 'plates', len(plates), 'refs', len(ch.refs), 'notes', len(ch.notes), 'cq', len(ch.cq), flush=True)
    if not LIMIT:
        json.dump(dict(title='K-우주인 매뉴얼: 우주의학', asof='2026-12-03', chapters=index), open(os.path.join(DOCS, 'data', 'index.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        json.dump(search, open(os.path.join(DOCS, 'data', 'search.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        json.dump(cards, open(os.path.join(DOCS, 'data', 'cards.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    else:
        json.dump(dict(title='K-우주인 매뉴얼: 우주의학', asof='2026-12-03', chapters=index), open(os.path.join(DOCS, 'data', 'index.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        json.dump(search, open(os.path.join(DOCS, 'data', 'search.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        json.dump(cards, open(os.path.join(DOCS, 'data', 'cards.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('cards', len(cards), 'search', len(search))

if LIMIT == 'G':
    g = chapters[-1]
    path = os.path.join(DOCS, 'data', 'ch', 'aG.json')
    d = json.load(open(path, encoding='utf-8'))
    d['fixes'] = build_g()
    json.dump(d, open(path, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('unresolved', len([r for r in d['fixes'] if not r['ch']]))
else:
    main()
