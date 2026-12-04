# arch-rebar-01 — 생성 프롬프트 초안 (v2 · 아직 호출 안 함)

## 공통 꼬리말 (모든 이미지 · 영상 프롬프트 끝에 똑같이)

```
Photorealistic architectural 3D render, Korean reinforced-concrete apartment under construction,
light grey board-formed exposed concrete with small tie holes, white plaster walls, overcast soft daylight,
pale white sky, clean architectural visualization, cutaway section view, vertical 9:16 composition,
muted grey palette, no people.
NO text, NO letters, NO numbers, NO labels, NO arrows, NO diagrams, NO red graphics, NO watermark-like logos.
```

- 레퍼런스는 빨간 그래픽 · 라벨까지 영상 안에 같이 만들어서 글자가 깨졌다 → **우리는 «깨끗한 화면»만 만들고 빨강은 전부 코드**.
- 카메라는 컷마다 **하나만**: slow push-in / static locked-off / slow lateral truck / slow pull-back.

## 시작 화면 이미지 (Nano Banana 2.1 · 1K · 9:16 · 3장)

| 이름 | 프롬프트 앞부분 |
|---|---|
| `A_start` | Exterior view of a 15-storey concrete apartment frame under construction, exposed columns, beams and slabs, seen from mid-height, one floor beam centered in frame |
| `B_start` | Grey concrete testing room, two identical cylindrical concrete test specimens standing side by side on a steel press base, plain grey background |
| `C_start` | Cutaway section of one floor: a single reinforced concrete beam spanning between two columns, the beam rendered semi-transparent like frosted glass revealing four steel rebars near its bottom edge |

- `B_start` · `C_start` 은 `A_start` 를 참고 이미지(`--ref`)로 넣어 재질 · 빛을 맞춘다.

## 영상 클립 (Gemini Omni 1.2 Flash · 이미지 → 영상 · 9:16 · 5초 × 3개)

시간 나눈 프롬프트(한 클립 안 3컷). **Omni 가 시간 나눈 프롬프트를 지키는지는 확인하지 못함** — 안 되면 아래 «대안 B».

**클립 A (0–5초)**
```
[00:00-00:01.2] Fast smooth push-in toward one concrete floor beam of the apartment frame.
[00:01.2-00:02.8] Cut to cutaway interior section: one concrete beam between two columns, floor above and below visible.
  A heavy dark steel ball drops onto the middle of the beam and lands with a heavy impact, dust puff. Camera static.
[00:02.8-00:05] Cut to close side view of the same beam, camera locked off. The beam bends very slightly downward in the middle.
+ 공통 꼬리말
```

**클립 B (5–10초)**
```
[00:00-00:01.4] Two concrete cylinder specimens; a steel press plate slowly descends onto the left one. Camera static.
[00:01.4-00:03] The left specimen holds firm. The right specimen is pulled from top and bottom and snaps cleanly in the middle.
[00:03-00:05] Cut to extreme close-up looking up at the underside of a concrete beam, slow lateral truck, fine hairline surface.
+ 공통 꼬리말
```

**클립 C (10–15초)**
```
[00:00-00:01.6] The semi-transparent beam with four rebars near the bottom, slow push-in. Camera otherwise steady.
[00:01.6-00:03] The steel ball drops onto the beam again; the beam stays firm, only a small dust puff.
[00:03-00:05] Slow pull-back out to the whole apartment concrete frame against a pale sky.
+ 공통 꼬리말
```

- 생성 소리는 쓰지 않는다(낭독 · 배경음 · 효과음은 따로). 
- **대안 B**: 컷마다 따로 3초씩 9개 생성 → 앞부분만 잘라 씀. 비용 27초분.

## 낭독 (Gemini 3.8 Flash TTS · 1건)

```
위에서 눌렀는데, 금은 아래에서 갑니다.
보가 휘면 윗면은 눌리고, 아랫면은 당겨지거든요.
콘크리트는 누르는 힘엔 강한데, 당기는 힘엔 약합니다.
그래서 당겨지는 아래쪽에 철근을 넣는 겁니다.
누르는 건 콘크리트가, 당기는 건 철근이.
```
- 93음절 · 목표 13~14초(1초 7음절, 레퍼런스 속도). 스타일: «또렷하고 빠른 다큐 해설, 문장 끝을 단정하게».
- 목소리는 2~3개를 같은 문장으로 비교해 고른다(TTS 는 무료 등급 됨).

## 코드 그래픽 좌표 맞추기

1. 클립을 받으면 컷마다 첫 · 끝 정지컷을 뽑는다(장면 바뀜 검출로 컷 시각도 잰다).
2. 정지컷 위에 기준점(보 윗면 양 끝 · 아랫면 · 쇠공 닿는 점)을 찍어 `anchors.json` 에 적는다.
3. 그래픽은 컷 안에서 첫 → 끝 좌표 사이를 시간에 따라 옮긴다(느린 카메라면 충분). 많이 어긋나면 그 컷만 OpenCV 로 점 추적.
