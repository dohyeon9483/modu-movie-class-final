"""3D 장면 그림 저장 + 장면 스케치(해결 노트 화면 전체) 찍기 — 과금 호출 없음.

    python projects/solve-001/make_pics.py pics       # office3d.html 의 장면 1~7 → pics/01.png … 07.png (1080×1260)
    python projects/solve-001/make_pics.py sketches   # index.html(해결 노트 화면) 구절마다 → sketches/s01.png … (1080×1920)

로컬 서버(작업 폴더 전체, launch.json «files», 포트 8790)를 쓴다. 꺼져 있으면 이 스크립트가 잠깐 띄운다.
"""
import functools
import http.server
import json
import socketserver
import sys
import threading
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

PROJ = Path(__file__).resolve().parent
ROOT = PROJ.parent.parent
BASE = "http://127.0.0.1:8790/projects/" + PROJ.name


def ensure_server():
    try:
        urllib.request.urlopen("http://127.0.0.1:8790/", timeout=2)
        return
    except Exception:
        pass
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    h.log_message = lambda *a: None
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 8790), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()


def pics(page):
    out = PROJ / "pics"; out.mkdir(exist_ok=True)
    page.set_viewport_size({"width": 1080, "height": 1260})
    page.goto(BASE + "/pics/office3d.html?scene=1")
    page.wait_for_function("window.READY === true", timeout=60000)
    for n in range(1, 8):
        page.evaluate(f"window.renderScene({n})")
        page.locator("#gl").screenshot(path=str(out / f"{n:02d}.png"))
        print(f"  pics/{n:02d}.png")


def sketches(page):
    out = PROJ / "sketches"; out.mkdir(exist_ok=True)
    page.set_viewport_size({"width": 1080, "height": 1920})
    page.goto(BASE + "/index.html?render")
    page.wait_for_function("window.READY === true", timeout=60000)
    # 제목 장면(구절 전) + 구절마다 가운데 시각
    times = page.evaluate("""() => { const d = window.DATA; return null; }""")
    beats = page.evaluate("""() => { const out=[]; for (let t=0; t<window.DURATION; t+=0.05) out.push(t); return out; }""")
    # index.html 이 구절 시각을 바깥에 내놓지 않으므로, 재생기 아래 줄(note)로 구절 번호가 바뀌는 순간을 찾는다
    marks = page.evaluate("""() => { const res=[]; let last=null; const n=document.getElementById('note');
        for (let t=0; t<window.DURATION; t+=0.05) { draw(t); const m=n.textContent.match(/구절 (\\d+)/); const k=m?+m[1]:0;
          if (k!==last) { res.push({k, t}); last=k; } } return res; }""")
    marks.append({"k": None, "t": page.evaluate("window.DURATION")})
    shots = []
    for a, b in zip(marks, marks[1:]):
        t = a["t"] + min(0.9, (b["t"] - a["t"]) * 0.7)      # 구절이 다 나타난 뒤(강조 · 튀어나옴이 끝난 뒤)
        shots.append((a["k"], round(t, 2)))
    for i, (k, t) in enumerate(shots, 1):
        page.evaluate(f"window.render({t})")
        page.locator("canvas").screenshot(path=str(out / f"s{i:02d}.png"))
        print(f"  sketches/s{i:02d}.png  {'제목' if not k else '구절 ' + str(k)}  {t}s")
    (out / "times.json").write_text(json.dumps(shots), encoding="utf-8")


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "pics"
    ensure_server()
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        page = b.new_page()
        page.on("pageerror", lambda e: print("  화면 오류:", e))
        (pics if what == "pics" else sketches)(page)
        b.close()
