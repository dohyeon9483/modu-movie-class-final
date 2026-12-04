"""dot-axon-01 소리 — 받은 음원 · 과금 없이 코드로만.

    python -I -X utf8 projects/dot-axon-01/make_sound.py

1) 시안(index.html)을 열어 window.SFX(컷마다 소리 시각) · DURATION · CUTS 를 읽는다 — 시안을 고치면 이 파일만 다시 돌리면 맞는다.
2) 이름 끝이 8 인 소리(8비트)는 여기서 합성해 audio/chip.wav 한 층으로, 나머지는 sound-kit 사전 소리로 audio/sfx.json 에.
3) 배경음악: sound-kit music_synth.py (100BPM, 한 마디 2.4초) — 장(章)마다 구간을 바꾼다.
4) sound-kit sfx_track.py 로 섞어 audio.wav (시안의 window.AUDIO) → loudcheck 로 수치 점검.
결과(새 파일): audio/chip.wav · audio/sfx.json · audio/bed.wav · audio/cues.md · audio.wav
"""
import functools
import http.server
import json
import math
import socketserver
import subprocess
import sys
import threading
import urllib.request
import wave
from pathlib import Path

import numpy as np
from playwright.sync_api import sync_playwright

PROJ = Path(__file__).resolve().parent
ROOT = PROJ.parent.parent
SK = ROOT / ".claude" / "skills"
OUT = PROJ / "audio"; OUT.mkdir(exist_ok=True)
SR = 44100
BPM = 100
BAR = 240 / BPM


def ensure_server():
    try:
        urllib.request.urlopen("http://127.0.0.1:8790/", timeout=2); return
    except Exception:
        pass
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT)); h.log_message = lambda *a: None
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 8790), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()


def read_page():
    ensure_server()
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--use-gl=angle", "--enable-unsafe-swiftshader"])
        pg = b.new_page(viewport={"width": 540, "height": 960})
        pg.goto(f"http://127.0.0.1:8790/projects/{PROJ.name}/index.html?still")
        pg.wait_for_function("window.READY === true", timeout=60000)
        data = pg.evaluate("({sfx: window.SFX, dur: window.DURATION, cuts: window.CUTS})")
        b.close()
    return data


# ───────── 8비트 소리 합성 ─────────
def t_(d): return np.arange(int(SR * d)) / SR


def sq(freq, d, duty=0.5, vol=0.5):
    t = t_(d); f = np.broadcast_to(freq, t.shape) if np.ndim(freq) else np.full_like(t, freq)
    ph = np.cumsum(f) / SR
    return vol * np.where((ph % 1) < duty, 1.0, -1.0)


def env(x, a=0.004, r=None, curve=3.0):
    n = len(x); e = np.ones(n); na = max(1, int(SR * a)); e[:na] = np.linspace(0, 1, na)
    e *= (1 - np.linspace(0, 1, n)) ** curve if r is None else 1
    return x * e


def slide(f0, f1, d): return np.geomspace(f0, f1, int(SR * d))


def noise(d, vol=0.5, seed=1): return vol * np.random.default_rng(seed).uniform(-1, 1, int(SR * d))


def hp(x, a=0.85):  # 한 극 고역 통과(쉬익 소리)
    y = np.zeros_like(x); prev = 0.0; px = 0.0
    for i, v in enumerate(x): prev = a * (prev + v - px); px = v; y[i] = prev
    return y


def cat(*parts, gap=0.0):
    out = []
    for p in parts: out += [p, np.zeros(int(SR * gap))]
    return np.concatenate(out)


NOTE = lambda n: 440 * 2 ** ((n - 69) / 12)   # MIDI → Hz
C5, E5, G5, C6, E6, G6 = 72, 76, 79, 84, 88, 91

CHIP = {
    "q8": lambda: cat(*[env(sq(NOTE(n), 0.055, 0.25, .45), curve=1.2) for n in (C5, E5, G5, C6)]),
    "ex8": lambda: cat(env(sq(NOTE(G5), 0.07, .5, .45), curve=1), env(sq(NOTE(C6) * (1 + .012 * np.sin(2 * np.pi * 9 * t_(0.26))), 0.26, .5, .45), curve=2)),
    "blip8": lambda: env(sq(1320, 0.045, .5, .35), curve=2),
    "tick8": lambda: env(sq(2100, 0.02, .5, .25), curve=2),
    "yawn8": lambda: env(sq(slide(620, 210, 0.75) * (1 + .03 * np.sin(2 * np.pi * 6 * t_(0.75))), 0.75, .5, .3), a=.03, curve=1.5),
    "land8": lambda: env(sq(slide(950, 480, 0.08), 0.08, .25, .4), curve=1.5),
    "down8": lambda: env(sq(slide(760, 160, 0.4), 0.4, .5, .35), curve=1),
    "fizz8": lambda: cat(env(sq(1800, 0.012, .5, .5), curve=1), env(hp(noise(0.5, .5, 3)), a=.005, curve=2.5)),
    "gulp8": lambda: cat(env(sq(slide(260, 150, 0.09), 0.09, .5, .45), curve=1.5), env(sq(slide(240, 140, 0.09), 0.09, .5, .4), curve=1.5), gap=0.07),
    "lock8": lambda: cat(env(sq(1250, 0.03, .5, .4), curve=1), env(sq(620, 0.06, .5, .4), curve=2)),
    "clink8": lambda: env((np.sin(2 * np.pi * 2650 * t_(0.3)) + .6 * np.sin(2 * np.pi * 3970 * t_(0.3))) * .3, a=.001, curve=4),
    "warn8": lambda: cat(*[env(sq(f, 0.09, .5, .4), curve=.5) for f in (880, 660, 880, 660)], gap=0.025),
    "heart8": lambda: cat(env(np.sin(2 * np.pi * slide(90, 45, 0.11)) * 0.9, a=.003, curve=2), env(np.sin(2 * np.pi * slide(80, 42, 0.1)) * 0.6, a=.003, curve=2), gap=0.06),
    "swipe8": lambda: env(hp(noise(0.12, .35, 5), .7) * np.linspace(.2, 1, int(SR * .12)), a=.01, curve=2),
    "jingle8": lambda: cat(cat(*[env(sq(NOTE(n), 0.09, .25, .4), curve=1) for n in (C5, E5, G5, C6, E6)]),
                           env(sum(sq(NOTE(n), 0.9, .5, .16) for n in (C5 + 12, E5 + 12, G5 + 12)), a=.005, curve=1.6)),
}


def write_wav(path, x, ch=1):
    x = np.clip(x, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(ch); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())


def main():
    data = read_page()
    dur, events, cuts = data["dur"], data["sfx"], data["cuts"]
    chip_ev = [e for e in events if e["name"].endswith("8")]
    lib_ev = [e for e in events if not e["name"].endswith("8")]
    missing = sorted({e["name"] for e in chip_ev} - set(CHIP))
    if missing: sys.exit(f"합성 정의가 없는 8비트 소리: {missing}")

    # 1) 8비트 층
    layer = np.zeros(int(SR * (dur + 1)))
    for e in chip_ev:
        s = CHIP[e["name"]]() * e["gain"]; i = int(e["t"] * SR); layer[i:i + len(s)] += s[: max(0, len(layer) - i)]
    layer *= 0.5
    write_wav(OUT / "chip.wav", layer[: int(SR * dur)])

    # 2) 사전 소리 시각표
    (OUT / "sfx.json").write_text(json.dumps([{"t": e["t"], "name": e["name"], "gain": e["gain"]} for e in lib_ev], ensure_ascii=False, indent=1), encoding="utf-8")

    # 3) 배경음악 — 장 시작이 몇 번째 마디인지로 구간을 나눈다
    bars = math.ceil(dur / BAR) + 1
    bar_of = lambda s: int(s // BAR) + 1                              # 그 시각이 든 마디(1부터)
    d0 = bar_of(next(c["start"] for c in cuts if c["stage"] == "D"))  # 숫자 무대 시작
    e0 = bar_of(next(c["start"] for c in cuts if c["stage"] == "E"))  # 광고 시작
    parts = [(1, 1, "intro"), (2, d0 - 2, "build"), (d0 - 1, d0 - 1, "break"), (d0, e0 - 2, "build"),
             (e0 - 1, e0 - 1, "break"), (e0, bars - 1, "drop"), (bars, bars, "outro")]
    plan = ",".join((f"{a}:{n}" if a == e else f"{a}-{e}:{n}") for a, e, n in parts if e >= a)
    run([sys.executable, "-I", "-X", "utf8", str(SK / "sound-kit/scripts/music_synth.py"), "--bpm", str(BPM), "--bars", str(bars), "--plan", plan, "--key", "D", "--out", str(OUT / "bed.wav")])

    # 4) 섞기 · 점검
    run([sys.executable, "-I", "-X", "utf8", str(SK / "sound-kit/scripts/sfx_track.py"), str(OUT / "sfx.json"), "--music", str(OUT / "bed.wav"),
         "--music-lufs", "-23", "--layer", f"{OUT / 'chip.wav'}:1.0", "--dur", f"{dur:.2f}", "--out", str(PROJ / "audio.wav")])
    run([sys.executable, "-I", "-X", "utf8", str(SK / "_shared/loudcheck.py"), str(PROJ / "audio.wav"), "--target", "-14"])

    rows = ["| 시각(초) | 컷 | 소리 | 종류 | 크기 |", "|---|---|---|---|---|"]
    rows += [f"| {e['t']:.2f} | {e['cut']} | {e['name']} | {'8비트 합성' if e['name'].endswith('8') else 'sound-kit 사전'} | {e['gain']} |" for e in events]
    (OUT / "cues.md").write_text(f"# 효과음 시각표 — {PROJ.name}\n\n배경음악: {BPM}BPM · {bars}마디 · plan `{plan}`\n\n" + "\n".join(rows) + "\n", encoding="utf-8")
    print(f"효과음 {len(events)}개(8비트 {len(chip_ev)} · 사전 {len(lib_ev)}) · 길이 {dur}초 · plan {plan}")


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(r.stdout[-2500:]); print(r.stderr[-1500:]) if r.returncode else None
    if r.returncode: sys.exit(f"실패: {' '.join(map(str, cmd[:4]))}")


if __name__ == "__main__":
    main()
