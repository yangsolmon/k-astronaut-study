"""K-우주인 매뉴얼 학습실 — 로컬 암호화 빌드 서버 (127.0.0.1 전용).

비밀번호는 브라우저 안에서만 쓰인다. 브라우저가 ../k-astronaut-study-private 의 평문 파일
(data/*.json, img/**/*.webp)을 받아 WebCrypto(PBKDF2-SHA256 600,000회 -> AES-256-GCM)로
하나씩 암호화한 뒤 암호문만 POST 하고, 이 서버는 그것을 docs/vault.json, docs/v/<id>.bin 에 쓴다.

사용:  python -I tools/serve_build.py [포트=8817] [출력폴더=docs]
  http://127.0.0.1:8817/build   비밀번호 정하기·암호화
  http://127.0.0.1:8817/docs/   앱 미리보기 (암호문 사용)
  http://127.0.0.1:8817/docs/?plain  평문 미리보기 (암호화 없이)
"""
import base64, gzip, json, mimetypes, re, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PRIV = ROOT.parent / "k-astronaut-study-private"
DOCS = ROOT / "docs"
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8817
OUTDIR = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else DOCS
VDIR = OUTDIR / "v"
ID_RE = re.compile(r"^[0-9a-f]{20}$")


def plain_files():
    out = []
    for f in sorted(PRIV.rglob("*")):
        if f.is_file() and f.suffix in (".json", ".webp"):
            out.append(f.relative_to(PRIV).as_posix())
    return out


def safe_priv(rel):
    f = (PRIV / rel).resolve()
    return f if PRIV.resolve() in f.parents and f.is_file() else None


class H(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype, extra=None):
        if isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        p = self.path.split("?")[0]
        if p in ("/", "/build"):
            return self._send(200, (ROOT / "tools" / "build.html").read_text(encoding="utf-8"), "text/html; charset=utf-8")
        if p == "/plain/list":
            return self._send(200, json.dumps(plain_files()), "application/json")
        if p.startswith("/plain/"):                      # JSON은 gzip으로 줄여서 암호화한다
            f = safe_priv(p[len("/plain/"):])
            if f:
                b = f.read_bytes()
                return self._send(200, gzip.compress(b, 9) if f.suffix == ".json" else b, "application/octet-stream")
        if p == "/docs":
            self.send_response(301); self.send_header("Location", "/docs/"); self.end_headers(); return
        if p.startswith("/docs/p/"):                     # 평문 미리보기용
            f = safe_priv(p[len("/docs/p/"):])
            if f:
                return self._send(200, f.read_bytes(), mimetypes.guess_type(f.name)[0] or "application/octet-stream")
        if p.startswith("/docs/"):
            rel = p[len("/docs/"):] or "index.html"
            base = OUTDIR if (rel == "vault.json" or rel.startswith("v/")) else DOCS
            f = (base / rel).resolve()
            if (base.resolve() in f.parents) and f.is_file():
                ctype = mimetypes.guess_type(f.name)[0] or "application/octet-stream"
                if f.suffix == ".webmanifest": ctype = "application/manifest+json"
                if f.suffix == ".js": ctype = "text/javascript; charset=utf-8"
                return self._send(200, f.read_bytes(), ctype)
        self._send(404, "not found", "text/plain")

    def do_POST(self):
        n = int(self.headers.get("Content-Length", "0"))
        if n <= 0 or n > 60_000_000:
            return self._send(400, "bad size", "text/plain")
        body = self.rfile.read(n)
        if self.path == "/save/vault":
            try:
                obj = json.loads(body)
                assert set(obj) == {"v", "kdf", "iter", "salt", "check"}
                assert obj["kdf"] == "PBKDF2-SHA256" and int(obj["iter"]) >= 300_000
                base64.b64decode(obj["salt"], validate=True); base64.b64decode(obj["check"], validate=True)
            except Exception:
                return self._send(400, "invalid payload", "text/plain")
            OUTDIR.mkdir(parents=True, exist_ok=True)
            (OUTDIR / "vault.json").write_text(json.dumps(obj), encoding="utf-8")
            return self._send(200, json.dumps({"ok": True}), "application/json")
        m = re.fullmatch(r"/save/f/([0-9a-f]+)", self.path)
        if m and ID_RE.match(m.group(1)):
            if len(body) < 28:
                return self._send(400, "too short", "text/plain")
            VDIR.mkdir(parents=True, exist_ok=True)
            (VDIR / (m.group(1) + ".bin")).write_bytes(body)
            return self._send(200, "ok", "text/plain")
        if self.path == "/save/prune":                   # 지금 목록에 없는 옛 암호문 정리
            try:
                keep = set(json.loads(body))
            except Exception:
                return self._send(400, "bad list", "text/plain")
            gone = [f for f in VDIR.glob("*.bin") if f.stem not in keep]
            for f in gone: f.unlink()
            return self._send(200, json.dumps({"removed": len(gone)}), "application/json")
        self._send(404, "not found", "text/plain")

    def log_message(self, fmt, *args):
        first = str(args[0]) if args else ""
        if "/plain/" in first or "/save/f/" in first or "/docs/v/" in first or "/docs/p/" in first:
            return
        sys.stderr.write("[build] " + (fmt % args) + "\n")


if __name__ == "__main__":
    print(f"Build server: http://127.0.0.1:{PORT}/build   (app: /docs/ , plain preview: /docs/?plain)", flush=True)
    ThreadingHTTPServer.request_queue_size = 128
    ThreadingHTTPServer.daemon_threads = True
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
