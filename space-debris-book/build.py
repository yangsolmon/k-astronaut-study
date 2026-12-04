#!/usr/bin/env python3
"""우주 쓰레기 책 빌드 스크립트.

content/chNN.html (작성 규칙: AUTHORING.md) + refs/chNN.json 을 읽어
단일 HTML(book.html)을 만들고 WeasyPrint로 PDF를 생성한다.

사용: python3 build.py [--chapters 1,2] [--no-pdf] [--out 파일명]
"""
import argparse, json, re, sys, html
from pathlib import Path
from bs4 import BeautifulSoup, NavigableString

ROOT = Path(__file__).resolve().parent
BOOK_TITLE = "우주 쓰레기"
BOOK_SUB = "궤도 환경의 위기와 지속가능한 우주"


def esc(s):
    return html.escape(str(s), quote=True)


def load_refs(n):
    p = ROOT / "refs" / f"ch{n:02d}.json"
    if not p.exists():
        return {}
    return json.loads(p.read_text(encoding="utf-8"))


class Chapter:
    def __init__(self, path):
        self.path = path
        raw = path.read_text(encoding="utf-8")
        self.soup = BeautifulSoup(raw, "html.parser")
        ch = self.soup.find("chapter")
        if ch is None:
            raise SystemExit(f"{path}: <chapter> 태그 없음")
        self.ch = ch
        self.num = int(ch.get("num"))
        self.title = ch.get("title")
        self.opener = ch.get("opener", "")
        self.opener_cap = ch.get("opener-cap", "")
        self.refs = load_refs(self.num)
        self.toc = []        # (level, id, text)
        self.figs = []       # (id, label, caption)
        self.terms = []      # (id, term)
        self.en_order = []   # ref keys in order of first citation
        self.warnings = []

    # ---------- transforms ----------
    def process(self):
        s, n = self.soup, self.num
        c2 = c3 = c4 = 0
        for h in self.ch.find_all(["h2", "h3", "h4"]):
            if h.name == "h2":
                c2 += 1; c3 = c4 = 0; label = f"{n}.{c2}"
            elif h.name == "h3":
                c3 += 1; c4 = 0; label = f"{n}.{c2}.{c3}"
            else:
                c4 += 1; label = f"{n}.{c2}.{c3}.{c4}"
            hid = f"s{label.replace('.', '-')}"
            h["id"] = hid
            text = h.get_text(" ", strip=True)
            num = s.new_tag("span", attrs={"class": "secnum"}); num.string = label
            h.insert(0, num)
            self.toc.append((h.name, hid, f"{label} {text}"))

        # figures
        fcount = 0
        for f in self.ch.find_all("fig"):
            fcount += 1
            fid = f"f{n}-{fcount}"
            label = f"그림 {n}-{fcount}"
            src = f.get("src", "")
            if src and not (ROOT / src).exists():
                self.warnings.append(f"이미지 없음: {src}")
            size = f.get("size", "")
            srcnote = f.get("src-note", "")
            fig = s.new_tag("figure", attrs={"id": fid, "class": size})
            if f.get("src2"):
                row = s.new_tag("div", attrs={"class": "figrow"})
                ks = [k for k in ("src", "src2", "src3") if f.get(k)]
                # 같은 높이로 맞춘 행: 각 그림의 가로세로비로 폭을 나눔
                from PIL import Image as _Im
                asp = []
                for k in ks:
                    try:
                        w_, h_ = _Im.open(ROOT / f.get(k)).size
                        asp.append(w_ / h_)
                    except Exception:
                        asp.append(1.4)
                gap = 3.0
                total_w = {"half": 120.0, "small": 100.0}.get(size, 160.0) - gap * (len(ks) - 1)
                hgt = min(total_w / sum(asp), 70.0)
                for k, a in zip(ks, asp):
                    cell = s.new_tag("div", attrs={"class": "cell", "style": f"width:{hgt * a:.1f}mm; height:{hgt:.1f}mm;"})
                    cell.append(s.new_tag("img", attrs={"src": f.get(k), "style": f"width:{hgt * a:.1f}mm; height:{hgt:.1f}mm;"}))
                    row.append(cell)
                    if not (ROOT / f.get(k)).exists():
                        self.warnings.append(f"이미지 없음: {f.get(k)}")
                fig.append(row)
            else:
                fig.append(s.new_tag("img", attrs={"src": src}))
            cap = s.new_tag("figcaption")
            sp = s.new_tag("span", attrs={"class": "fignum"}); sp.string = label
            cap.append(sp)
            capt = f.get_text(" ", strip=True)
            for child in list(f.contents):
                cap.append(child.extract() if not isinstance(child, NavigableString) else NavigableString(str(child)))
            if srcnote:
                ss = s.new_tag("span", attrs={"class": "src"}); ss.string = srcnote
                cap.append(ss)
            fig.append(cap)
            f.replace_with(fig)
            self.figs.append((fid, label, capt))

        tcount = 0
        for t in self.ch.find_all("tbl"):
            tcount += 1
            tid = f"t{n}-{tcount}"
            label = f"표 {n}-{tcount}"
            wrap = s.new_tag("div", attrs={"class": "tablewrap", "id": tid})
            cap = s.new_tag("p", attrs={"class": "tcap"})
            sp = s.new_tag("span", attrs={"class": "fignum"}); sp.string = label
            cap.append(sp); cap.append(NavigableString(t.get("caption", "")))
            wrap.append(cap)
            for child in list(t.contents):
                wrap.append(child.extract() if not isinstance(child, NavigableString) else NavigableString(str(child)))
            if t.get("src-note"):
                p = s.new_tag("p", attrs={"class": "tsrc"}); p.string = t.get("src-note")
                wrap.append(p)
            t.replace_with(wrap)
            self.figs.append((tid, label, t.get("caption", "")))

        # boxes
        for b in self.ch.find_all("box"):
            d = s.new_tag("div", attrs={"class": "box"})
            if b.get("title"):
                p = s.new_tag("p", attrs={"class": "boxtitle"}); p.string = b.get("title")
                d.append(p)
            for child in list(b.contents):
                d.append(child.extract() if not isinstance(child, NavigableString) else NavigableString(str(child)))
            b.replace_with(d)

        # quotes in body
        for q in self.ch.find_all("quote"):
            bq = s.new_tag("blockquote", attrs={"class": "q"})
            o = q.find("orig"); k = q.find("ko")
            if o:
                p = s.new_tag("p", attrs={"class": "orig"}); p.append(NavigableString(o.get_text()))
                bq.append(p)
            if k:
                p = s.new_tag("p", attrs={"class": "ko"}); p.append(NavigableString(k.get_text()))
                bq.append(p)
            ref = q.get("ref")
            if ref:
                p = bq.find_all("p")[-1] if bq.find_all("p") else bq
                p.append(s.new_tag("cite", attrs={"ref": ref}))
            q.replace_with(bq)

        # footnotes (terms)
        tc = 0
        for fn in self.ch.find_all("fn"):
            tc += 1
            term = fn.get("term", "").strip()
            span = s.new_tag("span", attrs={"class": "fn", "id": f"fn{n}-{tc}"})
            if term:
                b = s.new_tag("b", attrs={"class": "term"}); b.string = term
                span.append(b); span.append(NavigableString(": "))
                self.terms.append((f"fn{n}-{tc}", term, fn.get_text(" ", strip=True)))
            for child in list(fn.contents):
                span.append(child.extract() if not isinstance(child, NavigableString) else NavigableString(str(child)))
            fn.replace_with(span)

        # endnote citations
        for c in self.ch.find_all("cite"):
            keys = [k.strip() for k in (c.get("ref") or "").split(",") if k.strip()]
            nums = []
            for k in keys:
                if k not in self.refs:
                    self.warnings.append(f"참고문헌 키 없음: {k}")
                    continue
                if k not in self.en_order:
                    self.en_order.append(k)
                nums.append(self.en_order.index(k) + 1)
            if not nums:
                c.decompose(); continue
            frag = BeautifulSoup("", "html.parser")
            out = []
            for i, num in enumerate(sorted(set(nums))):
                a = s.new_tag("a", attrs={"class": "en", "href": f"#en{n}-{num}", "id": f"enc{n}-{num}-{id(c)}-{i}"})
                a.string = f"{num}" if i == 0 else f",{num}"
                out.append(a)
            c.replace_with(*out)

        unused = [k for k in self.refs if k not in self.en_order]
        if unused:
            self.warnings.append(f"인용되지 않은 참고문헌(미주에 미포함): {', '.join(unused)}")

    def render(self):
        n = self.num
        abstract = self.ch.find("abstract")
        abs_html = ""
        if abstract:
            abs_html = f'<div class="abstract">{abstract.decode_contents()}</div>'
            abstract.decompose()
        opener_img = ""
        if self.opener:
            if not (ROOT / self.opener).exists():
                self.warnings.append(f"오프너 이미지 없음: {self.opener}")
            opener_img = f'<img class="open-img" src="{esc(self.opener)}"/><p class="open-cap">{esc(self.opener_cap)}</p>'
        body = self.ch.decode_contents()
        parts = [f'<section class="chapter" id="ch{n}">',
                 f'<div class="chapter-opener"><p class="num">CHAPTER {n:02d}</p>'
                 f'<h1 id="c{n}">{esc(self.title)}</h1>{opener_img}{abs_html}</div>',
                 body]
        # endnotes
        if self.en_order:
            parts.append(f'<section class="endnotes"><h2 class="en-title" id="en{n}">참고문헌</h2>')
            for i, k in enumerate(self.en_order, 1):
                r = self.refs[k]
                h = [f'<div class="endnote" id="en{n}-{i}">']
                h.append(f'<p class="en-head"><span class="n">[{i}]</span>{esc(r.get("short", ""))}</p>')
                h.append(f'<p class="en-cite">{esc(r["cite"])}</p>')
                if r.get("url"):
                    h.append(f'<p class="en-url">{esc(r["url"])}</p>')
                if r.get("summary"):
                    h.append('<p class="en-label">▣ 요지</p><div class="en-sum">')
                    for line in r["summary"]:
                        h.append(f'<p><span class="b">·</span>{esc(line)}</p>')
                    h.append('</div>')
                qs = r.get("quotes") or []
                if qs:
                    h.append('<p class="en-label">▣ 발췌·인용 (원문 / 한글 번역)</p>')
                    for q in qs:
                        loc = f' <span style="color:#777">({esc(q["loc"])})</span>' if q.get("loc") else ""
                        h.append(f'<div class="en-q"><p class="orig">“{esc(q["orig"])}”{loc}</p><p class="ko">→ {esc(q["ko"])}</p></div>')
                h.append('</div>')
                parts.append("".join(h))
            parts.append('</section>')
        self.toc.append(("h2", f"en{n}", f"참고문헌"))
        parts.append('</section>')
        return "\n".join(parts)


def build(chapters, make_pdf=True, out="우주쓰레기.pdf", bare=False):
    chs = []
    for p in sorted((ROOT / "content").glob("ch*.html")):
        m = re.match(r"ch(\d+)\.html", p.name)
        if not m:
            continue
        if chapters and int(m.group(1)) not in chapters:
            continue
        c = Chapter(p); c.process(); chs.append(c)
    bodies = [c.render() for c in chs]

    for c in chs:
        for w in c.warnings:
            print(f"[경고] 제{c.num}장: {w}", file=sys.stderr)

    # TOC
    toc = ['<nav class="toc"><ul>']
    toc.append('<li class="lx"><a href="#preface">머리말</a></li>')
    toc.append('<li class="lx"><a href="#guide">일러두기</a></li>')
    toc.append('<li class="lx"><a href="#lof">그림·표 목차</a></li>')
    for c in chs:
        toc.append(f'<li class="l1"><a href="#c{c.num}">제{c.num}장 {esc(c.title)}</a></li>')
        for lvl, hid, text in c.toc:
            if lvl == "h2":
                toc.append(f'<li class="l2"><a href="#{hid}">{esc(text)}</a></li>')
    toc.append('<li class="lx"><a href="#abbr">부록 A. 약어</a></li>')
    toc.append('<li class="lx"><a href="#gloss">부록 B. 용어 해설 색인</a></li>')
    toc.append('</ul></nav>')

    lof = ['<nav class="toc lof"><ul>']
    for c in chs:
        lof.append(f'<li class="l1"><a href="#c{c.num}">제{c.num}장 {esc(c.title)}</a></li>')
        for fid, label, cap in c.figs:
            short = cap if len(cap) < 40 else cap[:38] + "…"
            lof.append(f'<li class="l2"><a href="#{fid}">{esc(label)}  {esc(short)}</a></li>')
    lof.append('</ul></nav>')

    # glossary
    terms = []
    for c in chs:
        for tid, term, desc in c.terms:
            terms.append((term, tid, c.num))
    merged = {}
    for term, tid, cn in terms:
        merged.setdefault(term, []).append((cn, tid))
    gl = ['<dl class="glossary">']
    for term in sorted(merged):
        refs = ", ".join(f'<a href="#{tid}" class="pgref">{cn}장 p.</a>' for cn, tid in merged[term])
        gl.append(f'<dt>{esc(term)}</dt><dd>{refs}</dd>')
    gl.append('</dl>')

    front = (ROOT / "content" / "front.html").read_text(encoding="utf-8") if (ROOT / "content" / "front.html").exists() else ""
    back = (ROOT / "content" / "back.html").read_text(encoding="utf-8") if (ROOT / "content" / "back.html").exists() else ""
    if bare:
        front = back = ""
    front = front.replace("{{TOC}}", "\n".join(toc)).replace("{{LOF}}", "\n".join(lof))
    back = back.replace("{{GLOSSARY}}", "\n".join(gl))

    doc = f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>{BOOK_TITLE} — {BOOK_SUB}</title>
<link rel="stylesheet" href="style.css"><style>.glossary a.pgref::after {{ content: target-counter(attr(href), page); }} .glossary a.pgref {{ color:#555; text-decoration:none; }}</style></head><body>
{front}
{''.join(bodies)}
{back}
</body></html>"""
    out_html = ROOT / (Path(out).stem + ".html")
    out_html.write_text(doc, encoding="utf-8")
    print(f"HTML 작성: {out_html}")
    if make_pdf:
        from weasyprint import HTML
        doc = HTML(filename=str(out_html), base_url=str(ROOT)).render()
        print(f"총 페이지: {len(doc.pages)}")
        doc.write_pdf(str(ROOT / out))
        # 뷰어에서 두 쪽 보기 시 홀수 쪽(장 시작면)이 오른쪽에 오도록 설정
        try:
            from pypdf import PdfReader, PdfWriter
            from pypdf.generic import NameObject
            w = PdfWriter(clone_from=str(ROOT / out))
            w._root_object[NameObject("/PageLayout")] = NameObject("/TwoPageRight")
            w.write(str(ROOT / out))
        except Exception as e:
            print(f"[알림] PageLayout 설정 실패: {e}")
        print(f"PDF 작성: {ROOT / out}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--chapters", default="")
    ap.add_argument("--no-pdf", action="store_true")
    ap.add_argument("--out", default="우주쓰레기.pdf")
    ap.add_argument("--bare", action="store_true", help="표지·목차·부록 없이 장만 빌드")
    a = ap.parse_args()
    chs = [int(x) for x in a.chapters.split(",") if x.strip()]
    build(chs, not a.no_pdf, a.out, a.bare)
