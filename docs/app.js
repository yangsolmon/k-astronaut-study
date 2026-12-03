'use strict';
/* K-우주인 매뉴얼 학습실 — 정적 단일 페이지 앱 (데이터: data/*.json, 진도: localStorage) */
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const strip = h => { const d = document.createElement('div'); d.innerHTML = h || ''; return d.textContent; };
const DAY = 864e5;
const INTERVALS = [0, 1, 3, 7, 16, 35]; // Leitner 상자별 복습 간격(일)
const TYPE_NAME = { q: '질문', co: '핵심 개념', term: '용어' };

/* ---------------- 저장소 ---------------- */
const KEY = 'kas.v1';
const S = Object.assign({ read: {}, pos: {}, last: null, srs: {}, memo: {}, marks: [], quiz: { n: 0, ok: 0 }, settings: { theme: 'auto', fs: 17 } }, JSON.parse(localStorage.getItem(KEY) || '{}'));
let saveT = 0;
function save() { clearTimeout(saveT); saveT = setTimeout(() => localStorage.setItem(KEY, JSON.stringify(S)), 150); }
function saveNow() { localStorage.setItem(KEY, JSON.stringify(S)); }

/* ---------------- 데이터 ---------------- */
// 내용은 비밀번호로 암호화된 v/<id>.bin 으로만 공개된다. 복호화한 내용은 메모리에만 둔다.
// ?plain 으로 열면(로컬 빌드 서버) 평문 p/<경로> 를 그대로 읽는다.
const PLAIN = new URLSearchParams(location.search).has('plain');
let CKEY = null, VTAG = '';
const hex = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join('');
const fid = async p => hex(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(p))).slice(0, 20);
const d64 = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
const b64 = u => { let s = ''; for (let i = 0; i < u.length; i += 0x8000) s += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000)); return btoa(s); };
async function fetchOK(u) { const r = await fetch(u); if (!r.ok) throw new Error(u + ' ' + r.status); return new Uint8Array(await r.arrayBuffer()); }
async function decryptBuf(buf) { return new Uint8Array(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: buf.subarray(0, 12) }, CKEY, buf.subarray(12))); }
async function loadBytes(path) {
  if (PLAIN) return fetchOK('p/' + path);
  return decryptBuf(await fetchOK(`v/${await fid(path)}.bin?v=${VTAG}`));
}
async function gunzip(u) { return new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('gzip'))).text(); }
const cache = {};
async function getJSON(p) {
  if (!cache[p]) cache[p] = loadBytes(p).then(async u => JSON.parse(PLAIN ? new TextDecoder().decode(u) : await gunzip(u)));
  return cache[p];
}
const imgCache = {};
function imgURL(p) {
  if (!imgCache[p]) imgCache[p] = loadBytes(p).then(u => URL.createObjectURL(new Blob([u], { type: 'image/webp' })));
  return imgCache[p];
}
const io = 'IntersectionObserver' in window ? new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { io.unobserve(e.target); showImg(e.target); } }), { rootMargin: '600px 0px' }) : null;
function showImg(el) { imgURL(el.dataset.src).then(u => { el.src = u; }).catch(() => { el.alt = '그림을 불러오지 못했습니다'; }); }
function hydrate(root) { $$('img[data-src]', root).forEach(el => io ? io.observe(el) : showImg(el)); }
let INDEX = null, CH = {}, ORDER = [];
const chLabel = c => c.id === 'c00' ? '머리말' : /^\d+$/.test(c.key) ? c.key + '장' : c.key;

/* ---------------- 공통 UI ---------------- */
function toast(msg) { const t = $('#toast'); t.textContent = msg; t.hidden = false; clearTimeout(t._t); t._t = setTimeout(() => t.hidden = true, 2200); }
function applySettings() {
  const th = S.settings.theme === 'auto' ? (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light') : S.settings.theme;
  document.documentElement.dataset.theme = th;
  document.documentElement.style.setProperty('--fs', S.settings.fs + 'px');
}
function setMain(html) { const m = $('#main'); m.innerHTML = html; window.scrollTo(0, 0); hydrate(m); return m; }
function navOn(key) { $$('.navlinks a').forEach(a => a.classList.toggle('on', a.dataset.nav === key)); $$('.toc a').forEach(a => { const on = a.dataset.id === key; a.classList.toggle('on', on); if (on) a.scrollIntoView({ block: 'nearest' }); }); }
function closeNav() { document.body.classList.remove('navopen'); }

function renderTOC() {
  let h = '', part = null;
  for (const c of INDEX.chapters) {
    if (c.part !== part && c.id !== 'c00') { part = c.part; h += `<div class="part">${esc(part || '')}</div>`; }
    const no = c.id === 'c00' ? '' : (/^\d+$/.test(c.key) ? c.key : c.key.replace('부록 ', ''));
    h += `<a href="#/ch/${c.id}" data-id="${c.id}"><span class="no">${esc(no)}</span><span>${esc(c.id === 'c00' ? '머리말' : c.short)}</span>${S.read[c.id] ? '<span class="chk">✓</span>' : ''}</a>`;
  }
  $('#toc').innerHTML = '<div class="toc">' + h + '</div>';
}

/* lightbox */
async function openLB(path, cap) { const lb = $('#lightbox'); $('img', lb).src = await imgURL(path); $('.lbcap', lb).innerHTML = cap || ''; lb.hidden = false; }
$('#lightbox').addEventListener('click', () => { $('#lightbox').hidden = true; $('#lightbox img').src = ''; });
document.addEventListener('keydown', e => { if (e.key === 'Escape') $('#lightbox').hidden = true; });
document.addEventListener('click', e => {
  const im = e.target.closest('img[data-zoom]');
  if (im) { e.preventDefault(); openLB(im.dataset.zoom, im.dataset.cap || ''); }
});

/* ---------------- 라우터 ---------------- */
async function route() {
  closeNav();
  const h = decodeURIComponent(location.hash.slice(1) || '/');
  const parts = h.split('?')[0].split('/').filter(Boolean);
  try {
    if (!parts.length) return home();
    if (parts[0] === 'ch') return chapter(parts[1], parts[2]);
    if (parts[0] === 'cards') return cards(new URLSearchParams(h.split('?')[1] || ''));
    if (parts[0] === 'quiz') return quiz();
    if (parts[0] === 'gallery') return gallery(parts[1]);
    if (parts[0] === 'search') return search(parts.slice(1).join('/'));
    if (parts[0] === 'notes') return notes();
    if (parts[0] === 'settings') return settings();
    home();
  } catch (err) { setMain(`<div class="wrap card">오류: ${esc(err.message)}</div>`); console.error(err); }
}
window.addEventListener('hashchange', () => { if (INDEX) route(); });

/* ---------------- 홈 ---------------- */
async function home() {
  navOn('home');
  const cardsAll = await getJSON('data/cards.json');
  const now = Date.now();
  const due = cardsAll.filter(c => S.srs[c.id] && S.srs[c.id].due <= now).length;
  const learned = cardsAll.filter(c => S.srs[c.id] && S.srs[c.id].box >= 3).length;
  const total = INDEX.chapters.length, readN = INDEX.chapters.filter(c => S.read[c.id]).length;
  const last = S.last && INDEX.chapters.find(c => c.id === S.last);
  const plates = INDEX.chapters.reduce((a, c) => a + c.nplate, 0);
  let h = `<div class="wrap">
  <section class="hero">
    <h1>K-우주인 매뉴얼: 우주의학</h1>
    <p>개정판(2026년 12월 기준) 전문을 장별로 읽고, 질문·핵심 개념·용어 카드와 퀴즈로 복습합니다.</p>
    <div class="stats">
      <div class="stat"><b>${readN}/${total}</b><span>읽은 장</span></div>
      <div class="stat"><b>${due}</b><span>오늘 복습할 카드</span></div>
      <div class="stat"><b>${learned}</b><span>익힌 카드 / ${cardsAll.length}</span></div>
      <div class="stat"><b>${plates}</b><span>도판(사진·그림)</span></div>
    </div>
    ${last ? `<a class="btn primary" href="#/ch/${last.id}">이어 읽기 · ${esc(chLabel(last))} ${esc(last.short || '')}</a>` : `<a class="btn primary" href="#/ch/c01">1장부터 읽기</a>`}
    <a class="btn" href="#/cards" style="margin-left:6px">복습 카드 ${due ? `(${due})` : ''}</a>
  </section>
  <div class="card small muted">공부 방법: ① 장을 읽으며 파란 <b>질문</b>에 스스로 답해 보고 ② 장 끝의 도판·최근 동향·용어를 훑은 뒤 ③ <b>읽음 완료</b>를 눌러 진도를 남깁니다. ④ <b>복습 카드</b>는 알았음/애매/다시 평가에 따라 1·3·7·16·35일 간격으로 다시 나옵니다.</div>`;
  let part = null, open = false;
  for (const c of INDEX.chapters) {
    if (c.id === 'c00') continue;
    if (c.part !== part) { if (open) h += '</div>'; part = c.part; h += `<h3 class="parth">${esc(part)}</h3><div class="grid">`; open = true; }
    h += `<a class="chcard ${S.read[c.id] ? 'done' : ''}" href="#/ch/${c.id}"><span class="no">${esc(chLabel(c))}</span><br>${esc(c.short)}<br><span class="muted small">질문 ${c.nq} · 개념 ${c.nco} · 도판 ${c.nplate}</span></a>`;
  }
  if (open) h += '</div>';
  setMain(h + '</div>');
}

/* ---------------- 장 읽기 ---------------- */
function blocksHTML(c) {
  const out = []; let list = null;
  const flush = () => { if (list) { out.push('<ul class="list">' + list.join('') + '</ul>'); list = null; } };
  c.blocks.forEach((b, i) => {
    if (b.t !== 'li') flush();
    const id = `b${i}`;
    switch (b.t) {
      case 'h2': out.push(`<h2 id="${id}">${esc(b.x)}</h2>`); break;
      case 'h3': out.push(`<h3 id="${id}">${esc(b.x)}</h3>`); break;
      case 'q': {
        const on = S.marks.some(m => m.ch === c.id && m.i === i);
        out.push(`<div class="q" id="${id}"><span class="tag">Q</span><span>${esc(b.x)}</span><button class="mk ${on ? 'on' : ''}" data-mark="${i}" title="책갈피">${on ? '★' : '☆'}</button></div>`); break;
      }
      case 'p': out.push(`<p id="${id}">${b.h}</p>`); break;
      case 'li': {
        list = list || [];
        const num = /^\d|^[①-⑳]|^[가-하]/.test(b.m || '');
        list.push(`<li id="${id}" class="${num ? 'num' : ''}">${num ? `<span class="m">${esc(b.m)}</span> ` : ''}${b.h}</li>`); break;
      }
      case 'co': out.push(`<aside class="co" id="${id}">${b.ti ? `<b class="t">${esc(b.ti)}</b>` : ''}${b.h}</aside>`); break;
      case 'box': out.push(`<section class="box" id="${id}"><h4>${esc(b.ti)}</h4><div>${b.h}</div></section>`); break;
      case 'img': out.push(`<figure id="${id}"><img data-src="${b.src}" width="${b.w}" height="${b.h}" loading="lazy" alt="${esc((b.alt || '').slice(0, 160))}" data-zoom="${b.src}"></figure>`); break;
      case 'cap': out.push(`<div class="cap ${b.k}" id="${id}">${b.h}</div>`); break;
      case 'src': out.push(`<div class="src" id="${id}">${esc(b.x)}</div>`); break;
    }
  });
  flush();
  return out.join('\n');
}

function platesHTML(c, withCh) {
  return '<div class="plates">' + c.plates.map((p, j) => {
    const cr = [p.credit, p.lic].filter(Boolean).join(' · ');
    const link = p.url ? ` · <a href="${esc(p.url)}" target="_blank" rel="noopener">원본</a>` : '';
    const capHtml = `<b>도판 ${esc(p.n)}.</b> ${esc(p.cap)}<br><small>${esc(cr)}</small>`;
    return `<div class="plate" id="p${j}"><img data-src="${p.src}" loading="lazy" alt="${esc(p.cap.slice(0, 120))}" data-zoom="${p.src}" data-cap="${esc(capHtml)}">
      <div class="pc">${withCh ? `<a href="#/ch/${withCh.id}">${esc(chLabel(withCh))}</a> · ` : ''}<b>도판 ${esc(p.n)}.</b> ${esc(p.cap)}<span class="cr">${esc(cr)}${link}</span></div></div>`;
  }).join('') + '</div>';
}

async function chapter(id, anchor) {
  const meta = INDEX.chapters.find(c => c.id === id);
  if (!meta) return home();
  navOn(id);
  const c = await getJSON(`data/ch/${id}.json`);
  CH[id] = c;
  if (id !== 'aG') { S.last = id; save(); }
  const idx = ORDER.indexOf(id);
  const prev = INDEX.chapters[idx - 1], next = INDEX.chapters[idx + 1];
  const pages = c.pages && c.pages[0] ? `인쇄본 ${c.pages[0]}${c.pages[1] && c.pages[1] !== c.pages[0] ? '–' + c.pages[1] : ''}쪽` : '';
  const ncards = (await getJSON('data/cards.json')).filter(k => k.ch === id).length;
  const secs = c.blocks.map((b, i) => b.t === 'h2' ? `<li><a href="#/ch/${id}/b${i}">${esc(b.x)}</a></li>` : '').join('');
  let h = `<div class="wrap reader">
    <div class="kicker">${esc(meta.part || '')}</div>
    <h1>${esc(id === 'c00' ? '머리말' : c.title)}</h1>
    <div class="meta">${pages ? `<span>${pages}</span>` : ''}${meta.nq ? `<span>질문 ${meta.nq}</span>` : ''}${meta.nco ? `<span>핵심 개념 ${meta.nco}</span>` : ''}${meta.nplate ? `<span>도판 ${meta.nplate}</span>` : ''}${meta.nref ? `<span>참고문헌 ${meta.nref}</span>` : ''}</div>
    <div class="chips">
      <button class="btn ${S.read[id] ? 'on' : ''}" id="readBtn" ${id === 'aG' ? 'hidden' : ''}>${S.read[id] ? '✓ 읽음 완료' : '읽음 완료로 표시'}</button>
      ${ncards ? `<a class="btn" href="#/cards?ch=${id}">이 장 카드 복습 (${ncards})</a>` : ''}
      ${c.plates.length ? `<a class="btn" href="#/ch/${id}/plates">도판 보기</a>` : ''}
      ${c.refs.length ? `<a class="btn" href="#/ch/${id}/refs">참고문헌</a>` : ''}
    </div>`;
  if (c.cq && c.cq.length) h += `<div class="cq"><h4>이 장에서 답하는 질문</h4><ol>${c.cq.map(q => `<li>${esc(q)}</li>`).join('')}</ol></div>`;
  if (secs) h += `<details class="minitoc card"><summary>이 장의 차례</summary><ol>${secs}</ol></details>`;
  if (id === 'aG') h += fixesHTML(c);
  else h += blocksHTML(c);
  if (c.plates.length) h += `<h2 class="sect-title" id="plates">도판과 사진 (${c.plates.length})</h2>` + platesHTML(c);
  if (c.trends && c.trends.length) h += `<h2 class="sect-title" id="trends">최근 동향 (2026년 12월 기준)</h2><ul class="trends">${c.trends.map(t => `<li>${esc(t)}</li>`).join('')}</ul>`;
  if (c.notes.length) h += `<h2 class="sect-title" id="notes">용어 풀이</h2><div class="notes"><dl>${c.notes.map(n => { const m = n.x.match(/^([^:：]{1,40})[:：]\s*([\s\S]+)$/); return m ? `<dt id="n${esc(n.n)}">${esc(m[1])}</dt><dd>${esc(m[2])}</dd>` : `<dd id="n${esc(n.n)}">${esc(n.x)}</dd>`; }).join('')}</dl></div>`;
  if (c.refs.length) h += `<h2 class="sect-title" id="refs">참고문헌 (${c.refs.length})</h2><div class="refs">${c.refs.map((r, j) => `<details id="r${j}"><summary><span class="rn">${esc(r.n)}</span>${esc(r.title)}</summary><div class="rb">${r.sum ? `<div><b>요지</b> ${esc(r.sum)}</div>` : ''}${r.en || r.ko ? `<div class="qt">${esc(r.en)}${r.ko ? `<br>${esc(r.ko)}` : ''}</div>` : ''}</div></details>`).join('')}</div>`;
  h += `<div class="memo card"><b>내 메모</b><textarea id="memo" placeholder="이 장에서 정리할 점, 헷갈리는 점…">${esc(S.memo[id] || '')}</textarea></div>
    <div class="chips" ${id === 'aG' ? 'hidden' : ''}><button class="btn ${S.read[id] ? 'on' : ''}" id="readBtn2">${S.read[id] ? '✓ 읽음 완료' : '읽음 완료로 표시'}</button></div>
    <div class="pager">${prev ? `<a href="#/ch/${prev.id}">← ${esc(chLabel(prev))} ${esc(prev.id === 'c00' ? '' : prev.short)}</a>` : '<span></span>'}${next ? `<a class="next" href="#/ch/${next.id}">${esc(chLabel(next))} ${esc(next.short)} →</a>` : '<span></span>'}</div>
  </div><div class="readbar"><i></i></div><div class="fab"><button id="topBtn" title="맨 위로">↑</button></div>`;
  const m = setMain(h);
  const toggleRead = () => {
    if (S.read[id]) delete S.read[id]; else S.read[id] = Date.now();
    saveNow(); renderTOC(); navOn(id);
    $$('#readBtn,#readBtn2').forEach(b => { b.classList.toggle('on', !!S.read[id]); b.textContent = S.read[id] ? '✓ 읽음 완료' : '읽음 완료로 표시'; });
    toast(S.read[id] ? '읽음 완료로 표시했습니다' : '읽음 표시를 해제했습니다');
  };
  $('#readBtn').onclick = toggleRead; $('#readBtn2').onclick = toggleRead;
  $('#topBtn').onclick = () => window.scrollTo({ top: 0, behavior: 'smooth' });
  $('#memo').oninput = e => { S.memo[id] = e.target.value; if (!e.target.value) delete S.memo[id]; save(); };
  m.addEventListener('click', e => {
    const b = e.target.closest('[data-mark]');
    if (!b) return;
    const i = +b.dataset.mark;
    const k = S.marks.findIndex(x => x.ch === id && x.i === i);
    if (k >= 0) S.marks.splice(k, 1); else S.marks.push({ ch: id, i, x: c.blocks[i].x, t: Date.now() });
    saveNow(); b.classList.toggle('on', k < 0); b.textContent = k < 0 ? '★' : '☆';
    toast(k < 0 ? '책갈피에 추가했습니다' : '책갈피를 지웠습니다');
  });
  // 위치 복원 / 앵커
  if (anchor) {
    requestAnimationFrame(() => {
      const el = document.getElementById(anchor);
      if (el) {
        if (el.tagName === 'DETAILS') el.open = true;
        el.scrollIntoView({ block: 'start' });
        el.classList.add('flash');
      }
    });
  } else if (S.pos[id] && id === S.last) {
    requestAnimationFrame(() => window.scrollTo(0, S.pos[id] * document.documentElement.scrollHeight));
  }
  trackScroll(id);
}

let scrollHandler = null;
function trackScroll(id) {
  if (scrollHandler) window.removeEventListener('scroll', scrollHandler);
  const bar = $('.readbar i');
  scrollHandler = () => {
    const de = document.documentElement;
    const r = de.scrollTop / Math.max(1, de.scrollHeight - innerHeight);
    if (bar) bar.style.width = (r * 100).toFixed(1) + '%';
    S.pos[id] = de.scrollTop / de.scrollHeight; save();
  };
  window.addEventListener('scroll', scrollHandler, { passive: true });
}

/* ---------------- 수정 내역(부록 G) ---------------- */
function fixesHTML(c) {
  const rows = c.fixes || [];
  const types = [...new Set(rows.map(r => r.type))];
  const cnt = t => rows.filter(r => r.type === t).length;
  let h = `<p>본문을 사실확인하여 고치거나 2026년 12월 기준으로 최신화한 내역입니다. 학습 본문에는 고친 내용만 실려 있습니다. (총 ${rows.length}건: ${types.map(t => `${esc(t)} ${cnt(t)}`).join(', ')})</p>
  <div class="opts"><select id="fxType"><option value="">전체 유형</option>${types.map(t => `<option>${esc(t)}</option>`).join('')}</select><input id="fxQ" type="search" placeholder="표 안에서 찾기" style="flex:1;min-width:140px;padding:6px 10px;border-radius:8px;border:1px solid var(--line);background:var(--panel);color:var(--ink)"></div>
  <table class="fx"><thead><tr><th>장·쪽</th><th>유형</th><th class="hide">고치기 전</th><th>고친 뒤</th></tr></thead><tbody>`;
  rows.forEach((r, i) => {
    h += `<tr data-t="${esc(r.type)}" data-s="${esc((r.find + ' ' + r.rep + ' ' + r.reason + ' ' + r.chname).toLowerCase())}">
      <td>${r.ch ? `<a href="#/ch/${r.ch}">${esc(r.chname)}</a>` : ''}${r.page ? `<br><span class="muted">${r.page}쪽</span>` : ''}</td>
      <td><span class="ty">${esc(r.type)}</span></td><td class="b hide">${esc(r.find)}</td>
      <td class="a">${esc(r.rep)}<details><summary class="muted small">근거</summary><div class="small">${esc(r.reason)}${(r.sources || []).map(s => `<br>· ${/^https?:/.test(s) ? `<a href="${esc(s)}" target="_blank" rel="noopener">${esc(s)}</a>` : esc(s)}`).join('')}</div></details></td></tr>`;
  });
  h += '</tbody></table>';
  setTimeout(() => {
    const f = () => { const t = $('#fxType').value, q = $('#fxQ').value.trim().toLowerCase(); $$('table.fx tbody tr').forEach(tr => tr.hidden = (t && tr.dataset.t !== t) || (q && !tr.dataset.s.includes(q))); };
    $('#fxType').onchange = f; $('#fxQ').oninput = f;
  });
  return h;
}

/* ---------------- 복습 카드 (Leitner) ---------------- */
let session = null;
async function cards(params) {
  navOn('cards');
  const all = await getJSON('data/cards.json');
  const ch = params.get('ch') || '';
  const kinds = (params.get('k') || 'q,co,term').split(',');
  const scope = params.get('s') || (ch ? 'ch' : 'read');
  const nNew = +(params.get('n') || 15);
  const now = Date.now();
  let pool = all.filter(c => kinds.includes(c.k));
  if (scope === 'ch' && ch) pool = pool.filter(c => c.ch === ch);
  else if (scope === 'read') { const r = Object.keys(S.read); pool = r.length ? pool.filter(c => S.read[c.ch]) : pool.filter(c => c.ch === 'c01'); }
  const due = pool.filter(c => S.srs[c.id] && S.srs[c.id].due <= now);
  const fresh = pool.filter(c => !S.srs[c.id]);
  const queue = [...shuffle(due), ...fresh.slice(0, nNew)];
  session = { queue, done: 0, ok: 0, params };
  const opts = INDEX.chapters.filter(c => c.id !== 'aG').map(c => `<option value="${c.id}" ${c.id === ch ? 'selected' : ''}>${esc(chLabel(c))} ${esc(c.id === 'c00' ? '' : c.short)}</option>`).join('');
  setMain(`<div class="study"><h1>복습 카드</h1>
    <div class="opts">
      <select id="scope"><option value="read" ${scope === 'read' ? 'selected' : ''}>읽은 장 전체</option><option value="all" ${scope === 'all' ? 'selected' : ''}>모든 장</option><option value="ch" ${scope === 'ch' ? 'selected' : ''}>한 장만</option></select>
      <select id="chSel" ${scope === 'ch' ? '' : 'hidden'}>${opts}</select>
      ${['q', 'co', 'term'].map(k => `<label><input type="checkbox" value="${k}" class="kind" ${kinds.includes(k) ? 'checked' : ''}> ${TYPE_NAME[k]}</label>`).join(' ')}
      <label>새 카드 <input id="nNew" type="number" min="0" max="100" value="${nNew}" style="width:64px"></label>
      <button class="btn" id="apply">적용</button>
    </div>
    <div class="muted small">복습 예정 ${due.length}장 · 새 카드 ${Math.min(fresh.length, nNew)}장 (남은 새 카드 ${fresh.length})${scope === 'read' && !Object.keys(S.read).length ? ' · 아직 읽음 표시한 장이 없어 1장 카드로 시작합니다.' : ''}</div>
    <div id="fcArea"></div></div>`);
  $('#scope').onchange = e => { $('#chSel').hidden = e.target.value !== 'ch'; };
  $('#apply').onclick = () => {
    const p = new URLSearchParams();
    p.set('s', $('#scope').value); if ($('#scope').value === 'ch') p.set('ch', $('#chSel').value);
    p.set('k', $$('.kind').filter(x => x.checked).map(x => x.value).join(',') || 'q');
    p.set('n', $('#nNew').value || 15);
    location.hash = '#/cards?' + p.toString();
  };
  showCard();
}
function shuffle(a) { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.random() * (i + 1) | 0;[a[i], a[j]] = [a[j], a[i]]; } return a; }
function showCard() {
  const area = $('#fcArea'); if (!area) return;
  const s = session;
  if (!s.queue.length) {
    area.innerHTML = `<div class="fc"><div class="front">오늘 분량을 마쳤습니다 🎉</div><p>이번에 ${s.done}장을 복습했고 그중 ${s.ok}장을 알았음으로 표시했습니다.</p><p class="muted small">다음 복습은 알았음 표시한 카드일수록 더 늦게 돌아옵니다. 범위를 바꾸거나 새 카드 수를 늘리면 더 공부할 수 있습니다.</p><a class="btn primary" href="#/">홈으로</a></div>`;
    return;
  }
  const c = s.queue[0];
  const meta = INDEX.chapters.find(x => x.id === c.ch);
  const st = S.srs[c.id];
  const anchor = typeof c.at === 'number' ? `b${c.at}` : (c.k === 'term' ? 'notes' : '');
  const front = c.k === 'term' ? `‘${esc(c.f)}’은(는) 무엇인가?` : c.k === 'co' ? `핵심 개념: ${esc(c.f)}` : esc(c.f);
  area.innerHTML = `<div class="fc">
    <span class="badge">${TYPE_NAME[c.k]}</span><span class="muted small">${esc(chLabel(meta))} ${esc(meta.short)} · 남은 ${s.queue.length}장${st ? ` · 상자 ${st.box}` : ' · 새 카드'}</span>
    <div class="front">${front}</div>
    <div class="muted small">${c.k === 'q' ? '먼저 스스로 답해 본 뒤 답을 확인하세요.' : c.k === 'co' ? '이 개념이 무엇을 뜻하는지 떠올려 보세요.' : '정의를 떠올려 보세요.'}</div>
    <div id="back" hidden class="back">${c.b.map(x => `<p>${x}</p>`).join('')}<p class="small"><a href="#/ch/${c.ch}/${anchor}">본문에서 보기 →</a></p></div>
    <div id="showWrap" style="margin-top:16px"><button class="btn primary" id="showBtn">답 보기 (Space)</button></div>
    <div class="grade" id="grade" hidden>
      <button class="g0" data-g="0">다시<small>곧 다시</small></button>
      <button class="g1" data-g="1">애매<small>${INTERVALS[Math.max(1, st ? st.box : 1)]}일 뒤</small></button>
      <button class="g2" data-g="2">알았음<small>${INTERVALS[Math.min(5, (st ? st.box : 0) + 1)]}일 뒤</small></button>
    </div></div>`;
  $('#showBtn').onclick = reveal;
  $$('#grade button').forEach(b => b.onclick = () => grade(+b.dataset.g));
}
function reveal() { const b = $('#back'); if (!b || !b.hidden) return; b.hidden = false; $('#showWrap').hidden = true; $('#grade').hidden = false; }
function grade(g) {
  const s = session, c = s.queue.shift();
  const st = S.srs[c.id] || { box: 0, due: 0, n: 0 };
  st.n++;
  if (g === 0) { st.box = 1; st.due = Date.now() + 10 * 60e3; s.queue.splice(Math.min(4, s.queue.length), 0, c); }
  else if (g === 1) { st.box = Math.max(1, st.box); st.due = Date.now() + INTERVALS[st.box] * DAY; }
  else { st.box = Math.min(5, st.box + 1); st.due = Date.now() + INTERVALS[st.box] * DAY; s.ok++; }
  S.srs[c.id] = st; s.done++; save();
  showCard();
}
document.addEventListener('keydown', e => {
  if (!$('#fcArea') || e.target.matches('input,textarea,select')) return;
  if (e.code === 'Space') { e.preventDefault(); reveal(); }
  else if (!$('#grade')?.hidden && ['1', '2', '3'].includes(e.key)) grade(+e.key - 1);
});

/* ---------------- 퀴즈 ---------------- */
let QZ = null;
async function quiz() {
  navOn('quiz');
  setMain(`<div class="study"><h1>퀴즈</h1>
    <div class="opts"><select id="qMode"><option value="term">용어 퀴즈: 설명을 보고 용어 고르기</option><option value="photo">사진 퀴즈: 도판을 보고 설명 고르기</option><option value="q">질문 퀴즈: 질문을 보고 어느 장인지 고르기</option></select>
    <select id="qScope"><option value="all">모든 장</option><option value="read">읽은 장만</option></select>
    <button class="btn primary" id="qStart">10문제 시작</button></div>
    <div class="muted small">누적 정답률 ${S.quiz.n ? Math.round(S.quiz.ok / S.quiz.n * 100) + '% (' + S.quiz.ok + '/' + S.quiz.n + ')' : '-'}</div>
    <div id="qArea"></div></div>`);
  $('#qStart').onclick = startQuiz;
}
async function startQuiz() {
  const mode = $('#qMode').value, scope = $('#qScope').value;
  const okCh = c => scope === 'all' || S.read[c];
  let items = [];
  if (mode === 'term' || mode === 'q') {
    const all = (await getJSON('data/cards.json')).filter(c => c.k === (mode === 'term' ? 'term' : 'q'));
    const pool = all.filter(c => okCh(c.ch));
    if (pool.length < 4) { toast('범위 안에 문제가 부족합니다. "모든 장"으로 바꿔 보세요.'); return; }
    items = shuffle(pool).slice(0, 10).map(c => {
      if (mode === 'term') {
        const ds = shuffle(all.filter(x => x.f !== c.f)).slice(0, 3).map(x => x.f);
        return { prompt: `<div class="front">${c.b[0]}</div><div class="muted small">위 설명에 해당하는 용어는?</div>`, answer: c.f, options: shuffle([c.f, ...ds]), ch: c.ch, at: 'notes' };
      }
      const meta = INDEX.chapters.find(x => x.id === c.ch);
      const label = x => `${chLabel(x)} ${x.short}`;
      const near = INDEX.chapters.filter(x => x.id !== c.ch && x.id !== 'aG' && x.id !== 'c00');
      const ds = shuffle(near).slice(0, 3).map(label);
      return { prompt: `<div class="front">${esc(c.f)}</div><div class="muted small">이 질문을 다루는 장은?</div>`, answer: label(meta), options: shuffle([label(meta), ...ds]), ch: c.ch, at: 'b' + c.at };
    });
  } else {
    const ids = INDEX.chapters.filter(c => c.nplate && okCh(c.id)).map(c => c.id);
    if (!ids.length) { toast('범위 안에 도판이 없습니다.'); return; }
    const chs = await Promise.all(ids.map(i => getJSON(`data/ch/${i}.json`)));
    const ps = chs.flatMap(c => c.plates.filter(p => (p.kind || 'photo') === 'photo' || !p.kind).map((p, j) => ({ ...p, ch: c.id, j })));
    const allP = chs.flatMap(c => c.plates);
    items = shuffle(ps).slice(0, 10).map(p => {
      const ds = shuffle(allP.filter(x => x.cap !== p.cap)).slice(0, 3).map(x => x.cap);
      return { prompt: `<img class="quizimg" data-src="${p.src}" alt="">`, answer: p.cap, options: shuffle([p.cap, ...ds]), ch: p.ch, at: 'p' + p.j };
    });
  }
  QZ = { items, i: 0, ok: 0 };
  showQ();
}
function showQ() {
  const a = $('#qArea'), q = QZ.items[QZ.i];
  if (!q) { a.innerHTML = `<div class="fc"><div class="front">결과: ${QZ.ok} / ${QZ.items.length}</div><button class="btn primary" onclick="startQuiz()">다시 풀기</button></div>`; return; }
  a.innerHTML = `<div class="fc"><span class="muted small">${QZ.i + 1} / ${QZ.items.length}</span>${q.prompt}${q.options.map((o, k) => `<button class="choice" data-k="${k}">${esc(o)}</button>`).join('')}<div id="qFb"></div></div>`;
  hydrate(a);
  $$('.choice', a).forEach(b => b.onclick = () => {
    if (a.dataset.lock === '1') return;
    a.dataset.lock = '1';
    const right = q.options[+b.dataset.k] === q.answer;
    $$('.choice', a).forEach(x => { if (q.options[+x.dataset.k] === q.answer) x.classList.add('right'); });
    if (!right) b.classList.add('wrong');
    QZ.ok += right; S.quiz.n++; S.quiz.ok += right; save();
    $('#qFb').innerHTML = `<p>${right ? '정답입니다.' : '오답입니다.'} <a href="#/ch/${q.ch}/${q.at}" target="_blank">본문에서 보기</a></p><button class="btn primary" id="qNext">다음</button>`;
    $('#qNext').onclick = () => { a.dataset.lock = ''; QZ.i++; showQ(); };
  });
}
window.startQuiz = startQuiz;

/* ---------------- 갤러리 ---------------- */
async function gallery(id) {
  navOn('gallery');
  const list = INDEX.chapters.filter(c => c.nplate);
  const sel = id || list[0].id;
  const c = await getJSON(`data/ch/${sel}.json`);
  setMain(`<div class="wrap"><h1>도판 갤러리</h1><p class="muted small">장마다 실은 사진·그림·그래프입니다. 그림을 누르면 크게 보입니다. 각 도판에 출처와 라이선스를 적었습니다.</p>
   <div class="opts"><select id="gSel">${list.map(x => `<option value="${x.id}" ${x.id === sel ? 'selected' : ''}>${esc(chLabel(x))} ${esc(x.short)} (${x.nplate})</option>`).join('')}</select>
   <a class="btn" href="#/ch/${sel}">이 장 읽기</a></div>${platesHTML(c, INDEX.chapters.find(x => x.id === sel))}</div>`);
  $('#gSel').onchange = e => location.hash = '#/gallery/' + e.target.value;
}

/* ---------------- 검색 ---------------- */
let SEARCH = null;
async function search(q) {
  navOn('');
  q = (q || '').trim();
  $('#searchInput').value = q;
  if (!q) return setMain('<div class="wrap"><h1>검색</h1><p class="muted">위 검색창에 낱말을 넣으세요. 여러 낱말은 모두 들어간 곳을 찾습니다.</p></div>');
  setMain('<div class="loading">검색 색인을 불러오는 중…</div>');
  SEARCH = SEARCH || (await getJSON('data/search.json')).map(r => [r[0], r[1], r[2], r[2].toLowerCase().replace(/\s+/g, ' '), r[3]]);
  const terms = q.toLowerCase().split(/\s+/).filter(Boolean);
  const hits = SEARCH.filter(r => terms.every(t => r[3].includes(t)));
  const byCh = {};
  hits.forEach(r => (byCh[r[0]] = byCh[r[0]] || []).push(r));
  const re = new RegExp('(' + terms.map(t => t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|') + ')', 'gi');
  const snip = t => { const lo = t.toLowerCase(); const p = Math.max(0, lo.indexOf(terms[0]) - 60); return (p ? '…' : '') + esc(t.slice(p, p + 220)).replace(re, '<mark>$1</mark>') + (t.length > p + 220 ? '…' : ''); };
  let h = `<div class="wrap"><h1>“${esc(q)}” 검색 결과</h1><p class="muted small">${hits.length}곳 · ${Object.keys(byCh).length}개 장</p>`;
  for (const c of INDEX.chapters) {
    const rs = byCh[c.id]; if (!rs) continue;
    h += `<h3 class="parth">${esc(chLabel(c))} ${esc(c.short)} <span class="muted small">(${rs.length})</span></h3>`;
    rs.slice(0, 30).forEach(r => {
      const where = typeof r[1] === 'string' ? (r[1][0] === 'r' ? '참고문헌' : '도판') : (r[4] ? '그림·표' : '본문');
      h += `<a class="hit" href="#/ch/${c.id}/${typeof r[1] === 'number' ? 'b' + r[1] : r[1]}"><span class="w">${where}</span> ${snip(r[2])}</a>`;
    });
    if (rs.length > 30) h += `<p class="muted small">… 이 장에서 ${rs.length - 30}곳 더</p>`;
  }
  setMain(h + '</div>');
}
$('#searchForm').addEventListener('submit', e => { e.preventDefault(); const q = $('#searchInput').value.trim(); location.hash = '#/search/' + encodeURIComponent(q); $('#searchInput').blur(); });

/* ---------------- 메모·책갈피 ---------------- */
function notes() {
  navOn('notes');
  const memos = Object.entries(S.memo).filter(([, v]) => v.trim());
  const marks = S.marks.slice().sort((a, b) => ORDER.indexOf(a.ch) - ORDER.indexOf(b.ch) || a.i - b.i);
  const nm = id => { const c = INDEX.chapters.find(x => x.id === id); return c ? chLabel(c) + ' ' + (c.short || '') : id; };
  setMain(`<div class="wrap"><h1>내 메모·책갈피</h1>
   <h3 class="parth">책갈피한 질문 (${marks.length})</h3>${marks.length ? marks.map(m => `<a class="hit" href="#/ch/${m.ch}/b${m.i}"><span class="w">${esc(nm(m.ch))}</span><br>${esc(m.x)}</a>`).join('') : '<p class="muted small">본문의 파란 질문 옆 ☆를 누르면 여기에 모입니다.</p>'}
   <h3 class="parth">장별 메모 (${memos.length})</h3>${memos.length ? memos.map(([id, v]) => `<div class="card"><a href="#/ch/${id}"><b>${esc(nm(id))}</b></a><div style="white-space:pre-wrap;margin-top:6px">${esc(v)}</div></div>`).join('') : '<p class="muted small">각 장 끝의 메모 칸에 적은 내용이 여기에 모입니다.</p>'}</div>`);
}

/* ---------------- 설정 ---------------- */
function settings() {
  navOn('settings');
  setMain(`<div class="wrap"><h1>설정</h1>
   <div class="card"><b>화면</b><div class="opts">
     <label>밝기 <select id="stTheme"><option value="auto">시스템 따라가기</option><option value="light">밝게</option><option value="dark">어둡게</option></select></label>
     <label>글자 크기 <input id="stFs" type="range" min="14" max="22" value="${S.settings.fs}"> <span id="stFsV">${S.settings.fs}px</span></label></div></div>
   <div class="card"><b>학습 기록</b><p class="small muted">진도·카드 기록·메모는 이 브라우저에만 저장됩니다. 다른 기기로 옮기려면 내보내기 파일을 그 기기에서 가져오세요.</p>
     <div class="chips"><button class="btn" id="exp">기록 내보내기</button><label class="btn">기록 가져오기<input id="imp" type="file" accept="application/json" hidden></label><button class="btn" id="rst">카드 기록만 초기화</button><button class="btn" onclick="lockAgain()">잠그기(기억한 비밀번호 지우기)</button></div></div>
   <div class="card small muted">자료: 『K-우주인 매뉴얼: 우주의학』 개정판(2026년 12월 3일 기준). 도판은 NASA·ESA·JAXA 등 공개 라이선스 자료이며 각 도판에 출처를 적었습니다.</div></div>`);
  $('#stTheme').value = S.settings.theme;
  $('#stTheme').onchange = e => { S.settings.theme = e.target.value; applySettings(); saveNow(); };
  $('#stFs').oninput = e => { S.settings.fs = +e.target.value; $('#stFsV').textContent = e.target.value + 'px'; applySettings(); save(); };
  $('#exp').onclick = () => { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([JSON.stringify(S)], { type: 'application/json' })); a.download = 'k-astronaut-study-기록.json'; a.click(); };
  $('#imp').onchange = async e => { try { const d = JSON.parse(await e.target.files[0].text()); Object.assign(S, d); saveNow(); applySettings(); renderTOC(); toast('기록을 가져왔습니다'); } catch { toast('파일을 읽지 못했습니다'); } };
  $('#rst').onclick = () => { if (confirm('카드 복습 기록을 모두 지울까요? 진도와 메모는 남습니다.')) { S.srs = {}; saveNow(); toast('카드 기록을 초기화했습니다'); } };
}

/* ---------------- 시작 ---------------- */
$('#menuBtn').onclick = () => document.body.classList.toggle('navopen');
$('#scrim').onclick = closeNav;
$('#themeBtn').onclick = () => { const cur = document.documentElement.dataset.theme; S.settings.theme = cur === 'dark' ? 'light' : 'dark'; applySettings(); saveNow(); };
matchMedia('(prefers-color-scheme: dark)').addEventListener('change', applySettings);
const RKEY = 'kas.key';
async function deriveKey(pw, v, extractable) {
  const base = await crypto.subtle.importKey('raw', new TextEncoder().encode(pw), 'PBKDF2', false, ['deriveKey']);
  return crypto.subtle.deriveKey({ name: 'PBKDF2', salt: d64(v.salt), iterations: v.iter, hash: 'SHA-256' }, base, { name: 'AES-GCM', length: 256 }, extractable, ['decrypt']);
}
async function keyWorks(v) {
  try { return new TextDecoder().decode(await decryptBuf(d64(v.check))) === 'k-astronaut-study-ok'; } catch { return false; }
}
async function unlock() {
  if (PLAIN) return;
  let v;
  try { v = JSON.parse(new TextDecoder().decode(await fetchOK('vault.json?t=' + Date.now()))); }
  catch { v = JSON.parse(new TextDecoder().decode(await fetchOK('vault.json'))); } // 오프라인이면 캐시본
  VTAG = v.salt.replace(/[^A-Za-z0-9]/g, '').slice(0, 10);
  try { // 이 기기에 기억한 열쇠
    const r = JSON.parse(localStorage.getItem(RKEY) || 'null');
    if (r && r.tag === VTAG) { CKEY = await crypto.subtle.importKey('raw', d64(r.k), 'AES-GCM', false, ['decrypt']); if (await keyWorks(v)) return; }
  } catch { }
  localStorage.removeItem(RKEY); CKEY = null;
  const lk = $('#lock'); lk.hidden = false; document.body.classList.add('locked');
  setTimeout(() => $('#lockPw').focus(), 50);
  await new Promise(done => {
    $('#lockForm').onsubmit = async e => {
      e.preventDefault();
      const msg = $('#lockMsg'), btn = $('#lockBtn');
      btn.disabled = true; msg.textContent = '여는 중…'; msg.className = '';
      const remember = $('#lockRemember').checked;
      CKEY = await deriveKey($('#lockPw').value, v, remember);
      if (await keyWorks(v)) {
        if (remember) localStorage.setItem(RKEY, JSON.stringify({ tag: VTAG, k: b64(new Uint8Array(await crypto.subtle.exportKey('raw', CKEY))) }));
        $('#lockPw').value = ''; lk.hidden = true; document.body.classList.remove('locked'); done();
      } else { CKEY = null; msg.textContent = '비밀번호가 맞지 않습니다.'; msg.className = 'bad'; btn.disabled = false; $('#lockPw').select(); }
    };
  });
}
function lockAgain() { localStorage.removeItem(RKEY); location.reload(); }
window.lockAgain = lockAgain;
(async function init() {
  applySettings();
  try { await unlock(); } catch (err) { $('#main').innerHTML = `<div class="wrap card">자료를 불러오지 못했습니다: ${esc(err.message)}</div>`; return; }
  INDEX = await getJSON('data/index.json');
  INDEX.chapters.forEach(c => { if (c.key.startsWith('부록')) c.part = '부록'; });
  ORDER = INDEX.chapters.map(c => c.id);
  renderTOC();
  route();
  if ('serviceWorker' in navigator && location.protocol !== 'file:') navigator.serviceWorker.register('sw.js').catch(() => { });
})();
