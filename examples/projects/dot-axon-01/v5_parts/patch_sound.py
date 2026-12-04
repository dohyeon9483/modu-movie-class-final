from pathlib import Path
p = Path(__file__).resolve().parent.parent / "make_sound.py"; t = p.read_text(encoding="utf-8")
a = t.index("    # 3) 배경음악"); b = t.index("    # 4) 섞기")
t = t[:a] + '''    # 3) 배경음악 — 이 영상 전용 곡(bgm_v5.py). sound-kit 기본 곡을 그대로 쓰지 않는다
    sys.path.insert(0, str(PROJ)); from bgm_v5 import compose, BPM as BGM_BPM
    bed, sections = compose(cuts, dur)
    write_wav(OUT / "bed.wav", bed)
    plan = f"전용 곡 «Adenosine Lullaby → AXON» {BGM_BPM}BPM"; bars = int(dur / (240 / BGM_BPM)) + 1
    (OUT / "bgm_sections.md").write_text(sections + "\n", encoding="utf-8")

''' + t[b:]
t = t.replace('"--music-lufs", "-23"', '"--music-lufs", "-22"')
t = t.replace('(OUT / "cues.md").write_text(f"# 효과음 시각표 — {PROJ.name}\n\n배경음악: {BPM}BPM · {bars}마디 · plan `{plan}`\n\n"',
              '(OUT / "cues.md").write_text(f"# 효과음 시각표 — {PROJ.name}\n\n배경음악: {plan}\n\n" + sections + "\n\n"')
p.write_text(t, encoding="utf-8"); print("ok", "bgm_v5" in t, "sections + " in t)
