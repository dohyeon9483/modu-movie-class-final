"""낭독(Charon)에 맞춰 360p 초안 3개를 구간별로 빠르게 · 느리게 해 15초 밑바탕을 만든다.
구간표는 timeline.json 에도 저장한다(편집실 index.html 이 읽음). 원본 클립은 고치지 않는다.
실행: python retime.py
"""
import json, subprocess
from pathlib import Path

HERE = Path(__file__).parent
CLIPS = {"A": "clips/A_360_v1.mp4", "B": "clips/B_360_v2.mp4", "C": "clips/C_360_v1.mp4"}
# (클립, 원본 시작, 원본 끝, 출력 길이, 무엇)
SEGS = [
    ("A", 0.0, 2.0, 1.45, "골조로 다가감 → 쇠공 착지(«눌렀는데»)"),
    ("A", 2.0, 5.0, 1.30, "착지 뒤 · 조금 다가감(빠르게)"),
    ("B", 0.0, 1.2, 0.25, "정지 · 먼지 걷힘(빠르게 지나감)"),
    ("B", 1.2, 2.0, 0.80, "보가 내려앉으며 휨(«보가 휘면»)"),
    ("B", 2.0, 3.0, 1.60, "카메라 아래로(«눌리고, 아랫면은 당겨지거든요»)"),
    ("B", 3.0, 3.8, 2.00, "보 아랫면 · 금 전(«콘크리트는 누르는 힘엔 강한데», 느리게)"),
    ("B", 3.8, 5.0, 1.50, "금이 생겨 자람(«당기는 힘엔 약합니다»)"),
    ("C", 0.0, 2.0, 2.40, "철근 넣은 보로 다가감(«그래서 … 철근을 넣는 겁니다»)"),
    ("C", 2.0, 3.0, 1.00, "쇠공 다시 떨어짐 · 버팀(«누르는 건»)"),
    ("C", 3.0, 5.0, 2.70, "뒤로 빠짐(«콘크리트가, 당기는 건 철근이.»)"),
]
OUT = "clips/base_360_v2.mp4"

inputs, parts, labels, t, table = [], [], [], 0.0, []
idx = {k: i for i, k in enumerate(CLIPS)}
for k in CLIPS: inputs += ["-i", CLIPS[k]]
for n, (c, s0, s1, d, what) in enumerate(SEGS):
    f = d / (s1 - s0)
    chain = f"[{idx[c]}:v]trim=start={s0}:end={s1},setpts=(PTS-STARTPTS)*{f:.5f},scale=360:640,setsar=1"
    chain += f",minterpolate=fps=24:mi_mode=mci" if f > 1.25 else ",fps=24"
    nf = round(d * 24)
    chain += f",tpad=stop_mode=clone:stop_duration=0.5,trim=end_frame={nf},setpts=PTS-STARTPTS[s{n}]"  # 끝 프레임이 모자라면 복제해 길이를 정확히
    parts.append(chain); labels.append(f"[s{n}]")
    d = nf / 24
    table.append({"clip": c, "src": [s0, s1], "out": [round(t, 3), round(t + d, 3)], "speed": round(1 / f, 2), "what": what})
    t += d
fc = ";".join(parts) + ";" + "".join(labels) + f"concat=n={len(SEGS)}:v=1:a=0[v]"
cmd = ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", fc, "-map", "[v]", "-c:v", "libx264", "-crf", "18", "-g", "12", "-pix_fmt", "yuv420p", OUT]
subprocess.run(cmd, cwd=HERE, check=True)
(HERE / "timeline.json").write_text(json.dumps({"base": OUT, "segments": table}, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", OUT, round(t, 2), "초")
