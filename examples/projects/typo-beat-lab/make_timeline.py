"""typo-beat-lab 박 목록(단일 출처).

화면(index.html)과 소리(make_sound.py)가 모두 이 결과(timeline.json)를 읽는다.
시각은 전부 «박 번호»(120BPM, 한 박 0.5초). 0.5 = 8분음표, 0.25 = 16분음표.
실행: python make_timeline.py  → timeline.json
"""
import json
from pathlib import Path

BPM = 120
BEAT = 60 / BPM

# 장면: 시작 박 · 박 수 · 레퍼런스 리서치의 어느 아이디어인지
SCENES = [
    {"id": "S1", "name": "획 조립 «박자»", "idea": "A 한글 획 조립", "b0": 0, "beats": 8},
    {"id": "S2", "name": "글자 드럼 «눈으로 듣는다»", "idea": "E 글자 사이로 지나가기(공이 글자를 두드림)", "b0": 8, "beats": 8},
    {"id": "S3", "name": "엘리베이터 «한 층씩»", "idea": "C 세로 엘리베이터 글자", "b0": 16, "beats": 8},
    {"id": "S4", "name": "팔레트 띠 빌드업", "idea": "F 팔레트 공개 컷", "b0": 24, "beats": 4},
    {"id": "S5", "name": "드롭 «장르»", "idea": "H 글꼴이 장르를 바꾼다", "b0": 28, "beats": 8},
    {"id": "S6", "name": "쉼 «받침 낙하»", "idea": "B 받침 낙하", "b0": 36, "beats": 4},
    {"id": "S7", "name": "줌 아웃 «한 쪽»", "idea": "G 줌 아웃 문장 + L 고정 층", "b0": 40, "beats": 8},
]

ev = []
def add(b, kind, **kw):
    ev.append({"b": b, "t": round(b * BEAT, 4), "kind": kind, **kw})

# S1 — «박» 8획(8분음표마다), «자» 5획, 완성 · 색 뒤집기
add(0, "downbeat")
STROKE_NOTES = [62, 65, 67, 69, 72, 74, 77, 79, 81, 79, 77, 74, 72]  # D단조 5음 음계로 오르내림
for i in range(13):
    add(0.5 + 0.5 * i, "stroke", i=i, note=STROKE_NOTES[i])
add(7, "flip")
add(8, "iris")  # v2: S1 화면 전체가 원 안으로 줄어 S2 의 공이 됨(7.5 출발 → 8 도착)

# S2 — 공이 낱말 위에 떨어지는 박(글자 = 북). 마지막은 공이 커지며 글자 뒤로(16 도착)
BOUNCES = [(8, 0, 0), (9, 0, 1), (10, 0, 2), (11, 1, 0), (12, 1, 1), (13, 1, 2), (13.5, 1, 1), (14, 1, 0), (15, 0, 1)]
for b, row, col in BOUNCES:
    add(b, "bounce", row=row, col=col)
add(16, "wipe")

# S3 — 줄이 한 박에 한 층씩 올라옴, 도착 종, 마지막 줄 글자 튀기(16분), 줄 퇴장(8분)
for i in range(4):
    add(17 + i, "floor", i=i)
add(21, "ding")
for i in range(4):
    add(21 + 0.25 * i, "hop", i=i)
for i in range(4):
    add(22 + 0.5 * i, "exit", i=i)
add(24, "doors")  # v2: 엘리베이터 문이 양쪽에서 닫히며 24 에 만남(= S4 시작)

# S4 — 칩 4장 낙하(8분), 강조가 점점 빨라짐(빌드업), 28 에 마지막 칩이 화면을 덮음
for i in range(4):
    add(24 + 0.5 * i, "chip", i=i)
for j, b in enumerate([26, 26.5, 27, 27.25, 27.5, 27.75]):
    add(b, "hl", i=j % 4)
add(28, "drop")

# S5 — 한 박에 글꼴 하나(장르), 반 박에 장르 이름표
GENRES = ["poster", "classic", "brush", "sf", "pop", "diary", "fairy", "game"]
for i, g in enumerate(GENRES):
    add(28 + i, "genre", i=i, g=g)
    add(28.5 + i, "label", i=i)

# S6 — 브레이크: «쉬» 등장, ㅁ 이 매달렸다 떨어져 38 에 받침으로 착지, 39 문장
add(36, "shwi")
add(37, "hang")
add(37.5, "snap")  # v2: 매단 줄이 끊김 → ㅁ 낙하 시작
add(38, "land")
add(39, "rest_text")

# S7 — 줌 아웃 두 번(박 도착), 줄 8개가 16분음표로 불 켜짐, 46 한 점으로 모임, 끝
add(40, "zoom_in")
add(42, "zoom1")
add(44, "zoom2")
for i in range(8):
    add(44 + 0.25 * i, "light", i=i)
add(46, "collapse")

TOTAL_BEATS = 48
out = {"bpm": BPM, "beat": BEAT, "total_beats": TOTAL_BEATS, "duration": TOTAL_BEATS * BEAT,
       "scenes": SCENES, "events": sorted(ev, key=lambda e: e["b"])}
p = Path(__file__).with_name("timeline.json")
p.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"timeline.json: {len(ev)} events, {out['duration']}s")
