"""index.html(커뮤니티 글 틀) + data.js → 줄마다 정지 시안 PNG(sketches/sNN.png) + 스토리보드용 scenes.json. 과금 호출 없음.

    python -I projects/ssul-axon-01/make_sketches.py

작업 폴더 서버(launch.json «files», 8790)를 쓴다. 꺼져 있으면 잠깐 띄운다.
장면 0 = 제목을 읽는 동안, 장면 n = 글 줄 n. 정지 시각은 그 줄이 나오고 0.7초 뒤(형광 상자가 다 그려진 때).
"""
import functools
import http.server
import json
import re
import socketserver
import threading
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

PROJ = Path(__file__).resolve().parent
ROOT = PROJ.parent.parent
BASE = "http://127.0.0.1:8790/projects/" + PROJ.name

STEP = {0: "① 주목"} | {k: "② 누가" for k in range(1, 6)} | {k: "③ 그런데" for k in range(6, 11)} | {k: "④ 에너지 드링크" for k in range(11, 17)}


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


def pic_desc(p):
    if not p:
        return ""
    if p.get("three") == "cups":
        a, b = p.get("from", 4), p.get("to", 4)
        return f"3D: 책상 위 커피잔 {a}잔" + (f" → {b}잔으로 차례로 늘어남" if b > a else "")
    if p.get("three") == "chat":
        return {"typing": "3D 카톡(대각선 / 로 나눔): 친구 입력 중 «…», 내 폰이 떨림",
                "ask": "3D 카톡: 친구 말풍선 «카페인 몇 mg인지 알아?»",
                "dunno": "3D 카톡: 내 말풍선 «몰라…» + 내 옆에 커피잔이 떠서 돌고 «? mg» 표",
                "guess": "3D 카톡: 친구 말풍선 «다 감으로 마시는 거야», 친구 웃음",
                "better": "3D 카톡: 친구 말풍선 «더 확실한 방법 있어»"}.get(p.get("step"), "3D 카톡")
    if p.get("src"):
        s = Path(p["src"]).name
        return f"그림 칸: {s}" + (" (캔 아래쪽 확대 + 형광 상자)" if p.get("box") else " (원본 그대로)")
    return f"그림 칸: 코드 그림 «{p.get('icon')}» {p.get('label') or ''}".strip()


def main():
    out = PROJ / "sketches"
    out.mkdir(exist_ok=True)
    ensure_server()
    with sync_playwright() as pw:
        b = pw.chromium.launch(args=["--use-gl=angle", "--enable-webgl", "--ignore-gpu-blocklist"])
        page = b.new_page(viewport={"width": 1080, "height": 1920})
        page.goto(f"{BASE}/index.html?render")
        page.wait_for_function("window.READY === true", timeout=60000)
        info = page.evaluate("""() => ({ dur: window.DURATION, timed: TIMED,
            lines: LINES.map(L => ({ who: L.who || '', text: L.text, start: L.start, end: L.end, pic: L.pic || null })),
            title: DATA.title, firstPic: DATA.firstPic })""")
        L = info["lines"]
        shots = [0.3] + [l["start"] + min(1.3, max(0.7, l["end"] - l["start"] - 0.05)) for l in L]   # 커피잔 · 형광 상자가 다 나온 때
        for n, t in enumerate(shots):
            page.evaluate(f"render({t})")
            page.locator("#c").screenshot(path=str(out / f"s{n:02d}.png"))
        b.close()
    print(f"정지 시안 {len(shots)}장 · 전체 {info['dur']:.1f}초 · {'낭독 시각' if info['timed'] else '읽는 시간(1초 9음절)'} 기준")

    who = {"me": "나", "other": "친구", "": "서술"}
    scenes = [{
        "no": 0, "start": 0, "end": round(L[0]["start"], 2),
        "screen": f"[{STEP[0]} · 나] 글 화면 틀(머리줄 «카페인 생존기 게시판» · 제목 · 닉네임) 등장. 제목을 읽는다. {pic_desc(info['firstPic'])}",
        "caption": info["title"], "sound": "낭독(도윤)", "note": "«광고» 표시(왼쪽 위) · «꾸민 사연 · 가상 제품»(닉네임 줄 오른쪽)은 처음부터 끝까지",
        "sketch": "sketches/s00.png"}]
    for i, l in enumerate(L, 1):
        end = L[i]["start"] if i < len(L) else info["dur"]
        scenes.append({
            "no": i, "start": round(l["start"], 2), "end": round(end, 2),
            "screen": f"[{STEP[i]} · {who[l['who']]}] 아래 대사 한 줄이 바뀐다. " + (pic_desc(l["pic"]) if l["pic"] else "그림은 그대로."),
            "caption": l["text"], "sound": f"낭독({ {'나': '도윤', '친구': '현준'}.get(who[l['who']], '') })",
            "note": "새로 넣은 줄" if i == 6 else "", "sketch": f"sketches/s{i:02d}.png"})
    data = {"title": "AXON 썰 광고 v3 — 커뮤니티 글 형식 스토리보드", "project": PROJ.name,
            "size": {"width": 1080, "height": 1920},
            "memo": "커뮤니티 글 틀(검은 바탕). ① 커피만 먹는 사람 주목(제목) → ② 게이머 · 직장인 · 운동하는 사람은 커피로 버팀 → ③ 친구가 카톡으로 물어봄: 커피는 카페인을 감으로 마심 → ④ 에너지 드링크(AXON). 목소리: 나 = 도윤 · 친구 = 현준(타입캐스트). 시각은 " + ("낭독 파일(voice/all.wav)에 맞춘 값." if info["timed"] else "낭독 전이라 읽는 시간으로 잡은 값."),
            "scenes": scenes}
    (PROJ / "scenes.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
