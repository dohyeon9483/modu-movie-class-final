// arch-rebar-01 — 비용 쓰기 전 확인용 시안(previs) 데이터. previs.html 이 이 파일만 읽는다.
// 이 파일이 v3 장면표의 원본이다(앞 판: scenes.json = v2 · scenes_v1.json = v1).
// 시각은 모두 초. 아직 생성 호출은 하지 않았다 — 아래 프롬프트는 «이렇게 넣을 예정»인 초안.
window.PREVIS = {
  title: "위에서 눌렀는데, 금은 아래에서 — 15초 건축 원리 쇼츠",
  version: "v3 · 2026-12-02 · 기획안(확인 전)",
  duration: 15,

  // 모든 이미지 · 영상 프롬프트 끝에 똑같이 붙이는 문구(공통 앵커)
  commonTail:
    "Photorealistic architectural 3D render, Korean reinforced-concrete apartment under construction, " +
    "light grey board-formed exposed concrete with small tie holes, white plaster walls, overcast soft daylight, " +
    "pale white sky, clean architectural visualization, vertical 9:16, muted grey palette, no people. " +
    "NO text, NO letters, NO numbers, NO labels, NO arrows, NO diagrams, NO red graphics, NO logos.",

  // 낭독(Gemini TTS 1건). 자막은 어절 하나씩, 음절 수 비율로 시각을 나눈다(실제 낭독을 받으면 다시 잰다)
  narration: [
    { start: 0.0, end: 2.6, text: "위에서 눌렀는데, 금은 아래에서 갑니다." },
    { start: 2.8, end: 5.6, text: "보가 휘면 윗면은 눌리고, 아랫면은 당겨지거든요." },
    { start: 5.8, end: 8.9, text: "콘크리트는 누르는 힘엔 강한데, 당기는 힘엔 약합니다." },
    { start: 9.1, end: 11.9, text: "그래서 당겨지는 아래쪽에 철근을 넣는 겁니다." },
    { start: 12.1, end: 14.5, text: "누르는 건 콘크리트가, 당기는 건 철근이." }
  ],

  // 생성 영상 3개 = Gemini Omni 1.2 Flash, 이미지 → 영상, 9:16, 5초, 소리는 버림
  clips: [
    {
      id: "A", start: 0, end: 5, color: "#6b8fb3",
      model: "gemini-omni-1.2-flash · 720p · 5초 (초안 360p)",
      startImage: {
        name: "A_start.png",
        model: "gemini-nano-banana-2.1 · 1K · 9:16",
        prompt: "Exterior of a 15-storey reinforced-concrete apartment frame under construction: exposed columns, beams and floor slabs, no facade panels yet, seen from mid-height at a slight low angle, one floor beam on the 5th floor centered in the frame."
      },
      segments: [
        { from: 0.0, to: 1.2, cut: "A-1",
          prompt: "[00:00-00:01.2] Smooth fast dolly push-in toward the centered floor beam of the concrete frame. Nothing else moves." },
        { from: 1.2, to: 2.8, cut: "A-2",
          prompt: "[00:01.2-00:02.8] Hard cut. Cutaway section of a single storey: one horizontal concrete beam spanning between two square columns, the floor slab above and the floor below visible, plain plastered back wall. Camera locked off, straight-on. A heavy dark steel ball falls from above and lands on the middle of the beam at 00:01.7 with a heavy impact and a small puff of concrete dust. The ball stays on the beam." },
        { from: 2.8, to: 5.0, cut: "A-3",
          prompt: "[00:02.8-00:05] Hard cut. Close side view of the same beam at eye level, camera locked off. Under the ball's weight the beam slowly sags very slightly downward in the middle. Nothing else moves." }
      ]
    },
    {
      id: "B", start: 5, end: 10, color: "#8a7fb0",
      model: "gemini-omni-1.2-flash · 720p · 5초 (초안 360p)",
      startImage: {
        name: "B_start.png",
        model: "gemini-nano-banana-2.1 · 1K · 9:16 · 참고 이미지 A_start.png",
        prompt: "Bright grey concrete materials testing room, two identical cylindrical concrete specimens about 30 cm tall standing side by side on a steel base plate, a steel press plate hovering above the left specimen, steel grips holding the top and bottom of the right specimen, plain grey wall."
      },
      segments: [
        { from: 0.0, to: 1.4, cut: "B-1",
          prompt: "[00:00-00:01.4] Camera locked off. The steel press plate slowly descends and presses down on top of the left specimen. The specimen does not break." },
        { from: 1.4, to: 3.0, cut: "B-2",
          prompt: "[00:01.4-00:03] Camera locked off. The left specimen keeps holding firm under the plate. The grips pull the right specimen apart vertically; at 00:02.4 it snaps cleanly in the middle with a small burst of concrete fragments." },
        { from: 3.0, to: 5.0, cut: "B-3",
          prompt: "[00:03-00:05] Hard cut. Extreme close-up looking straight up at the smooth underside of a concrete beam, slow lateral truck to the right. Clean surface, no cracks." }
      ]
    },
    {
      id: "C", start: 10, end: 15, color: "#5f9e8a",
      model: "gemini-omni-1.2-flash · 720p · 5초 (초안 360p)",
      startImage: {
        name: "C_start.png",
        model: "gemini-nano-banana-2.1 · 1K · 9:16 · 참고 이미지 A_start.png",
        prompt: "Cutaway section of one storey: a single concrete beam spanning between two square columns, the beam rendered semi-transparent like frosted glass so that four steel reinforcing bars running along its full length near the bottom edge are clearly visible, slab above and floor below."
      },
      segments: [
        { from: 0.0, to: 1.6, cut: "C-1",
          prompt: "[00:00-00:01.6] Slow dolly push-in toward the semi-transparent beam. The four rebars near its bottom stay clearly visible." },
        { from: 1.6, to: 3.0, cut: "C-2",
          prompt: "[00:01.6-00:03] Camera steady. The heavy dark steel ball falls onto the middle of the beam at 00:02.0; the beam does not bend, only a tiny puff of dust." },
        { from: 3.0, to: 5.0, cut: "C-3",
          prompt: "[00:03-00:05] Slow smooth pull-back and rise out to the whole concrete apartment frame against a pale sky; the beam turns back into ordinary opaque concrete." }
      ]
    }
  ],

  // 컷(화면이 바뀌는 단위) — 9개. view 는 previs 의 3D 대역 화면 이름
  cuts: [
    { id: "A-1", clip: "A", start: 0.0, end: 1.2, view: "frameIn",  camera: "빠른 밀어 들어가기" },
    { id: "A-2", clip: "A", start: 1.2, end: 2.8, view: "dropA",    camera: "고정 · 정면" },
    { id: "A-3", clip: "A", start: 2.8, end: 5.0, view: "bend",     camera: "고정 · 옆 가까이" },
    { id: "B-1", clip: "B", start: 5.0, end: 6.4, view: "press",    camera: "고정" },
    { id: "B-2", clip: "B", start: 6.4, end: 8.0, view: "snap",     camera: "고정" },
    { id: "B-3", clip: "B", start: 8.0, end: 10.0, view: "under",   camera: "올려다보며 옆으로" },
    { id: "C-1", clip: "C", start: 10.0, end: 11.6, view: "xray",   camera: "느린 밀어 들어가기" },
    { id: "C-2", clip: "C", start: 11.6, end: 13.0, view: "dropC",  camera: "고정" },
    { id: "C-3", clip: "C", start: 13.0, end: 15.0, view: "frameOut", camera: "뒤로 빠지며 올라감" }
  ],

  // 비트 — 확인용으로 잘게 나눈 단위(20개). ai = 생성 영상 안에서 일어나는 것, code = 코드로 얹는 것
  beats: [
    { no: 1,  start: 0.0,  end: 0.3,  cut: "A-1", screen: "공사 중인 아파트 골조가 보이고 카메라가 빠르게 다가간다.",
      ai: ["골조 전경", "빠른 밀어 들어가기"], code: ["자막 «위에서»", "배경음 시작(베이스 펄스)"] },
    { no: 2,  start: 0.3,  end: 1.2,  cut: "A-1", screen: "5층 보 하나에 빨간 네모 테두리가 그려진다 — «이 보를 본다».",
      ai: ["계속 다가감"], code: ["빨간 테두리 그리기(0.3초)", "자막 «눌렀는데,»", "효과음 «틱»"] },
    { no: 3,  start: 1.2,  end: 1.7,  cut: "A-2", screen: "단면으로 바뀐다. 위에서 쇠공이 떨어진다.",
      ai: ["컷 바뀜(단면)", "쇠공 떨어짐"], code: ["자막 «금은»"] },
    { no: 4,  start: 1.7,  end: 2.2,  cut: "A-2", screen: "쇠공이 보 가운데에 닿는다. 빨간 원이 퍼지고 «누 름»이 쾅.",
      ai: ["쇠공 닿음", "먼지 조금"], code: ["빨간 원 3겹 퍼짐(보 윗면 원근)", "큰 낱말 «누 름» + 뒤 테두리 글자", "화면 흔들림 0.25초", "효과음 «쿵»"] },
    { no: 5,  start: 2.2,  end: 2.8,  cut: "A-2", screen: "보 아랫면에 빨간 금이 번쩍 생긴다.",
      ai: ["쇠공 보 위에 그대로"], code: ["빨간 네온 금(아랫면)", "자막 «아래에서 · 갑니다.»", "효과음 «빠직»"] },
    { no: 6,  start: 2.8,  end: 3.6,  cut: "A-3", screen: "보 옆모습 가까이. 보가 휘기 시작한다. 윗면에 흰 화살표가 서로 민다.",
      ai: ["컷 바뀜(옆 가까이)", "보가 살짝 휨"], code: ["흰 화살표 →← (윗면)", "빨간 라벨 «압축»", "자막 «보가 · 휘면»"] },
    { no: 7,  start: 3.6,  end: 4.4,  cut: "A-3", screen: "아랫면에 빨간 화살표가 바깥으로 당긴다.",
      ai: ["휨 유지"], code: ["빨간 화살표 ←→ (아랫면)", "빨간 라벨 «인장»", "자막 «윗면은 · 눌리고,»"] },
    { no: 8,  start: 4.4,  end: 5.0,  cut: "A-3", screen: "가운데 큰 낱말 «휨».",
      ai: ["휨 유지"], code: ["큰 낱말 «휨»", "자막 «아랫면은»"] },
    { no: 9,  start: 5.0,  end: 5.7,  cut: "B-1", screen: "시험실. 시편 두 개. 왼쪽 위로 누르는 판이 내려온다.",
      ai: ["컷 바뀜(시험실)", "누르는 판 내려옴"], code: ["빨간 화살표 ↓ + 라벨 «누르기»", "자막 «당겨지거든요.»"] },
    { no: 10, start: 5.7,  end: 6.4,  cut: "B-1", screen: "판이 왼쪽 시편을 누른다. 버틴다.",
      ai: ["판이 누름", "시편 그대로"], code: ["자막 «콘크리트는 · 누르는»", "효과음 유압 «웅—»"] },
    { no: 11, start: 6.4,  end: 7.2,  cut: "B-2", screen: "왼쪽 계기판 바늘이 끝까지 올라간다.",
      ai: ["왼쪽 시편 버팀"], code: ["계기판(왼쪽) «누르기» 바늘 끝까지 — 숫자 없음", "자막 «힘엔 · 강한데,»"] },
    { no: 12, start: 7.2,  end: 8.0,  cut: "B-2", screen: "오른쪽 시편이 당겨지다 가운데가 끊어진다. 오른쪽 바늘은 조금만.",
      ai: ["오른쪽 시편 당겨짐", "끊어짐 + 조각 튐"], code: ["계기판(오른쪽) «당기기» 바늘 조금", "자막 «당기는 · 힘엔»", "효과음 «딱»"] },
    { no: 13, start: 8.0,  end: 9.0,  cut: "B-3", screen: "보 아랫면을 올려다본다. 빨간 금이 가지 치며 자란다.",
      ai: ["컷 바뀜(아랫면)", "옆으로 천천히 이동"], code: ["빨간 네온 금 자람", "라벨 «인장 균열» + 점선 지시선", "자막 «약합니다.»", "효과음 지지직"] },
    { no: 14, start: 9.0,  end: 10.0, cut: "B-3", screen: "금이 더 밝아지고 화면 가장자리가 어두워진다.",
      ai: ["옆으로 이동 계속"], code: ["금 빛 강해짐", "가장자리 어둡게", "자막 «그래서»", "배경음 한 박 비움"] },
    { no: 15, start: 10.0, end: 10.8, cut: "C-1", screen: "반투명한 보 속에 철근 4가닥. 흰 스캔선이 위에서 아래로.",
      ai: ["컷 바뀜(반투명 보)", "철근 보임", "느린 밀어 들어가기"], code: ["스캔선 위→아래", "자막 «당겨지는 · 아래쪽에»", "효과음 «휘잉»"] },
    { no: 16, start: 10.8, end: 11.6, cut: "C-1", screen: "철근이 빨갛게 빛나고 치수선 · 라벨이 붙는다. «철 근».",
      ai: ["밀어 들어가기 계속"], code: ["철근 빨간 빛", "치수선 + 라벨 «철근 — 아래쪽»", "큰 낱말 «철 근»", "자막 «철근을 · 넣는 · 겁니다.»", "효과음 «칭»"] },
    { no: 17, start: 11.6, end: 12.3, cut: "C-2", screen: "쇠공이 다시 떨어진다. 보가 버틴다.",
      ai: ["쇠공 떨어짐", "보 그대로 · 먼지 조금"], code: ["빨간 원 퍼짐", "자막 «누르는 · 건»", "효과음 «쿵» → «텅»"] },
    { no: 18, start: 12.3, end: 13.0, cut: "C-2", screen: "빛나는 경로선이 철근을 따라 양쪽 기둥으로 흘러 내려간다.",
      ai: ["정지"], code: ["빨간 경로선(철근 → 기둥)", "자막 «콘크리트가,»", "효과음 «슈욱»"] },
    { no: 19, start: 13.0, end: 14.0, cut: "C-3", screen: "뒤로 빠지며 골조 전체. 큰 낱말 두 줄.",
      ai: ["뒤로 빠지며 올라감"], code: ["큰 낱말 «철 근 / 콘 크 리 트» + 뒤 테두리 글자", "자막 «당기는 · 건 · 철근이.»", "효과음 «쿵»"] },
    { no: 20, start: 14.0, end: 15.0, cut: "C-3", screen: "글자가 머물고 끝난다.",
      ai: ["빠지기 계속"], code: ["큰 낱말 머묾", "배경음 마지막 마디"] }
  ]
};
