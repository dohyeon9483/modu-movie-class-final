"""낭독(Charon)에 맞춰 360p 초안 3개를 구간별로 빠르게 · 느리게 · 멈춰서 15초 밑바탕을 만든다. (v2: 멈춤 구간 추가)
원칙: 물체에 붙는 그래픽은 «멈춘 화면»에만 얹는다. 카메라가 다가가거나 내려가거나 빠지는 동안에는 붙는 그래픽 없음.
구간표는 timeline.json 에도 저장(편집실 index.html 이 읽음). 원본 클립은 고치지 않는다. 앞 판: retime_v1.py
실행: python retime.py
"""
import json, subprocess
from pathlib import Path

HERE = Path(__file__).parent
CLIPS = {"A": "clips/A_360_v1.mp4", "B": "clips/B_360_v2.mp4", "C": "clips/C_360_v1.mp4"}
# (클립, 원본 시작, 원본 끝, 출력 길이, 무엇) — 시작 == 끝 이면 그 프레임에서 멈춤
SEGS = [
    ("A", 0.0, 2.0, 1.45, "골조로 다가감 → 쇠공 착지(«눌렀는데»)"),
    ("A", 2.0, 5.0, 1.30, "착지 뒤 · 조금 다가감(빠르게)"),
    ("B", 0.0, 1.2, 0.25, "정지 · 먼지 걷힘(빠르게 지나감)"),
    ("B", 1.2, 2.0, 0.80, "보가 내려앉으며 휨(«보가 휘면»)"),
    ("B", 2.0, 2.0, 1.65, "멈춤 · 휜 보 위에 압축/인장(«윗면은 눌리고, 아랫면은 당겨지거든요»)"),
    ("B", 2.0, 3.5, 1.15, "카메라 아래로(«콘크리트는 누르는 힘엔»)"),
    ("B", 3.5, 3.8, 0.30, "보 아랫면 · 금 전"),
    ("B", 3.8, 4.9, 1.20, "금이 생겨 자람(영상 그대로, «강한데, 당기는 힘엔»)"),
    ("B", 4.9, 4.9, 0.90, "멈춤 · 금 마지막 화면에 금 빛 효과(«약합니다»)"),
    ("C", 0.0, 1.6, 1.00, "(스캔 전환) 철근 넣은 보로 다가감(«그래서 당겨지는»)"),
    ("C", 1.6, 1.6, 1.30, "멈춤 · 철근 빛(«아래쪽에 철근을 넣는 겁니다»)"),
    ("C", 1.6, 2.6, 0.90, "쇠공 다시 떨어짐 · 버팀(«누르는 건 콘크리트가»)"),
    ("C", 2.6, 3.3, 0.35, "조금 뒤로 빠짐"),
    ("C", 3.3, 3.3, 1.45, "멈춤 · 콘크리트(누름) / 철근(당김) 강조(«콘크리트가, 당기는 건 철근이»)"),
    ("C", 3.3, 4.9, 1.38, "끝까지 뒤로 빠짐 · 아웃트로 «철근 콘크리트»"),
    ("C", 4.9, 4.9, 1.08, "멈춤 · 마무리 멘트 «그게 철근 콘크리트의 원리입니다»"),
]
OUT = "clips/base_360_v4.mp4"

inputs, parts, labels, t, table = [], [], [], 0.0, []
idx = {k: i for i, k in enumerate(CLIPS)}
for k in CLIPS: inputs += ["-i", CLIPS[k]]
for n, (c, s0, s1, d, what) in enumerate(SEGS):
    nf = round(d * 24)
    if s1 - s0 < 1e-6:   # 멈춤: 그 시각의 프레임 하나를 늘림
        chain = (f"[{idx[c]}:v]trim=start={s0}:duration=0.2,setpts=PTS-STARTPTS,fps=24,scale=360:640,setsar=1,"
                 f"trim=end_frame=1,tpad=stop_mode=clone:stop_duration={d + 0.5},trim=end_frame={nf},setpts=PTS-STARTPTS[s{n}]")
        f = None
    else:
        f = d / (s1 - s0)
        chain = f"[{idx[c]}:v]trim=start={s0}:end={s1},setpts=(PTS-STARTPTS)*{f:.5f},scale=360:640,setsar=1"
        chain += ",minterpolate=fps=24:mi_mode=mci" if f > 1.25 else ",fps=24"
        chain += f",tpad=stop_mode=clone:stop_duration=0.5,trim=end_frame={nf},setpts=PTS-STARTPTS[s{n}]"
    parts.append(chain); labels.append(f"[s{n}]")
    d = nf / 24
    table.append({"clip": c, "src": [s0, s1], "out": [round(t, 3), round(t + d, 3)], "speed": (round(1 / f, 2) if f else 0), "hold": f is None, "what": what})
    t += d
fc = ";".join(parts) + ";" + "".join(labels) + f"concat=n={len(SEGS)}:v=1:a=0[v]"
cmd = ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", fc, "-map", "[v]", "-c:v", "libx264", "-crf", "18", "-g", "12", "-pix_fmt", "yuv420p", OUT]
subprocess.run(cmd, cwd=HERE, check=True)
(HERE / "timeline.json").write_text(json.dumps({"base": OUT, "segments": table}, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", OUT, round(t, 3), "초")
for s in table: print(f'{s["out"][0]:6.2f}–{s["out"][1]:6.2f}  {s["clip"]} {s["src"]}  {"멈춤" if s["hold"] else "x" + str(s["speed"])}  {s["what"]}')
