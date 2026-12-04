// arch-rebar-01 — 비용 쓰기 전 확인용 시안(previs) 데이터. previs.html 이 이 파일만 읽는다.
// v4(2026-12-02): 클립마다 «한 테이크» — 클립 안에서 컷 없이 카메라가 이어서 움직인다.
//   A → B 는 A 의 마지막 화면을 B 의 시작 화면으로 써서 끊김 없이 잇는다.
//   B → C 한 번만 화면이 바뀌고, 그 순간은 코드 스캔 전환으로 가린다.
// 앞 판: previs-data_v1.js(클립 안 3컷 · 시험실 장면)
// 시각은 모두 초. 아직 생성 호출은 하지 않았다 — 아래 프롬프트는 «이렇게 넣을 예정»인 초안.
window.PREVIS = {
  title: "위에서 눌렀는데, 금은 아래에서 — 15초 건축 원리 쇼츠",
  version: "v6 · 2026-12-02 · 휨을 B 초반으로 · A/B 360p 초안 반영 · 기획안(확인 전)",
  duration: 15,

  commonTail:
    "Photorealistic architectural 3D render, Korean reinforced-concrete apartment under construction, " +
    "light grey board-formed exposed concrete with small tie holes, white plaster walls, overcast soft daylight, " +
    "pale white sky, clean architectural visualization, vertical 9:16, muted grey palette, no people. " +
    "Single continuous shot, NO cuts, NO scene changes. " +
    "NO text, NO letters, NO numbers, NO labels, NO arrows, NO diagrams, NO red graphics, NO logos.",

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
      link: "시작: 새 이미지 A_start · 끝 화면 → 클립 B 의 시작 화면으로 넘김",
      startImage: {
        name: "A_start.png = A_start_3.png (2026-12-02 확정 · A_start_2 에서 가운데 칸 난간 지움)",
        model: "gemini-nano-banana-2.1 · 1K · 9:16",
        prompt: "Front view of a 7-storey reinforced-concrete apartment frame under construction, no facade: identical bays of columns, beams and floor slabs with plain plastered back walls, seen straight-on from mid-height and far away. The central bay on the middle floor is exactly in the center of the frame."
      },
      segments: [
        { from: 0.0, to: 1.2, cut: "A-1",
          prompt: "[00:00-00:01.2] Smooth fast dolly push-in straight toward the central bay on the middle floor until that bay fills the frame: one concrete beam spanning between two columns, floor beams above and below, plain plastered back wall." },
        { from: 1.2, to: 2.8, cut: "A-2",
          prompt: "[00:01.2-00:02.8] The camera keeps the same front-on framing and nearly stops. A heavy polished bright stainless-steel ball (light silver, clearly brighter than the concrete) falls from above into the bay and lands on the middle of the beam at 00:01.7 with a heavy impact and a small puff of concrete dust. The ball stays on the beam." },
        { from: 2.8, to: 5.0, cut: "A-3",
          prompt: "[00:02.8-00:05] Without cutting, the camera slowly arcs to the right and moves closer to a three-quarter view of the beam, while the beam sags very slightly downward in the middle under the ball's weight." }
      ]
    },
    {
      id: "B", start: 5, end: 10, color: "#8a7fb0",
      model: "gemini-omni-1.2-flash · 720p · 5초 (초안 360p v2: clips/B_360_v2.mp4 · 프롬프트 prompt_clipB_v2.txt)",
      link: "시작: 클립 A 의 마지막 화면(따로 생성 안 함, 비용 0) → 끊김 없이 이어짐",
      startImage: {
        name: "B_start.png = 클립 A 의 마지막 프레임(ffmpeg 로 뽑음 · 생성 안 함)",
        model: "없음(비용 0)",
        prompt: "— 이미지 프롬프트 없음. A 가 끝난 화면(3/4 옆 · 보가 살짝 휜 상태 · 쇠공이 보 위)을 그대로 첫 화면으로 쓴다."
      },
      segments: [
        { from: 0.0, to: 2.0, cut: "B-1",
          prompt: "PART 1 (00:00-00:02) - THE CAMERA IS LOCKED AND DOES NOT MOVE AT ALL. Under the ball's heavy weight, the concrete beam and the floor slab on it slowly sink and bend downward. The middle of the beam drops clearly - by about half of the beam's own height - forming an obvious shallow U-shaped curve, while both ends stay rigidly fixed to the two columns. The ball moves down together with the sinking middle. Clearly visible, exaggerated, like an engineering demonstration." },
        { from: 2.0, to: 3.5, cut: "B-2",
          prompt: "PART 2 (00:02-00:03.5) - The beam stays bent. The camera moves smoothly straight DOWN (pedestal down) past the beam and tilts UP at the same time, ending below the beam looking up at the bent beam's underside. The camera does not move closer to the ball and does not move sideways." },
        { from: 3.5, to: 5.0, cut: "B-3",
          prompt: "PART 3 (00:03.5-00:05) - Camera below the beam looking up at its underside, almost still. A thin dark crack opens at the center of the beam's bottom face (the lowest, most bent point) and slowly grows upward into the side of the beam, branching slightly. The beam does not break apart and the ball does not fall." }
      ]
    },
    {
      id: "C", start: 10, end: 15, color: "#5f9e8a",
      model: "gemini-omni-1.2-flash · 720p · 5초 (초안 360p)",
      link: "시작: 새 이미지 C_start(A 와 같은 칸, 철근 넣은 보) · B→C 화면 바뀜은 코드 스캔선으로 가림",
      startImage: {
        name: "C_start.png = C_start_2.png (2026-12-02 · 공 · 줄 없음, 아래쪽 철근 2줄만)",
        model: "gemini-nano-banana-2.1 · 1K · 9:16 · C_start_1 을 참고 이미지로 편집(C_start_1 = A 1.6초 화면 + A_start 참고)",
        prompt: "Edit the reference image. Keep everything exactly the same ... (1) Remove the steel ball and its cable completely. (2) Remove the single steel bar near the TOP edge of the beam, so only the two steel reinforcing bars near the BOTTOM edge remain. — 전문: prompt_C_start_v2.txt"
      },
      segments: [
        { from: 0.0, to: 1.6, cut: "C-1",
          prompt: "PART 1 (00:00-00:01.6) - Slow, smooth dolly push-in toward the beam, straight on. Nothing else happens; the space above the beam stays empty. (At the start there is NO ball in the frame.)" },
        { from: 1.6, to: 3.0, cut: "C-2",
          prompt: "PART 2 (00:01.6-00:03) - The camera holds still. At 00:01.8 a heavy polished bright stainless-steel ball (same ball as before; diameter about 40% of the opening between the columns) drops into the frame from above and lands on the middle of the beam at 00:02.1. The beam does NOT bend and does NOT crack. Only a very small puff of dust." },
        { from: 3.0, to: 5.0, cut: "C-3",
          prompt: "PART 3 (00:03-00:05) - Without cutting, the camera slowly pulls back and rises until the whole concrete apartment frame is visible against a pale sky. The beam with the ball stays straight and intact." }
      ]
    }
  ],

  // 구간 — 한 테이크 안에서 일이 바뀌는 단위(화면은 끊기지 않는다). view 는 previs 3D 이름
  cuts: [
    { id: "A-1", clip: "A", start: 0.0, end: 1.2, camera: "골조 → 가운데 칸으로 쭉 다가감" },
    { id: "A-2", clip: "A", start: 1.2, end: 2.8, camera: "다가온 화면 그대로 · 거의 정지" },
    { id: "A-3", clip: "A", start: 2.8, end: 5.0, camera: "이어서 오른쪽으로 돌며 3/4 가까이" },
    { id: "B-1", clip: "B", start: 5.0, end: 7.0, camera: "카메라 고정 · 보가 내려앉으며 휨" },
    { id: "B-2", clip: "B", start: 7.0, end: 8.5, camera: "곧장 아래로 내려가며 올려다봄" },
    { id: "B-3", clip: "B", start: 8.5, end: 10.0, camera: "보 아래에서 올려다봄 · 거의 정지 · 금" },
    { id: "C-1", clip: "C", start: 10.0, end: 11.6, camera: "(스캔 전환) 새 시작 화면 · 천천히 다가감" },
    { id: "C-2", clip: "C", start: 11.6, end: 13.0, camera: "정지" },
    { id: "C-3", clip: "C", start: 13.0, end: 15.0, camera: "이어서 뒤로 빠지며 올라감" }
  ],

  beats: [
    { no: 1,  start: 0.0,  end: 0.3,  cut: "A-1", screen: "멀리서 본 공사 중인 골조. 카메라가 가운데 칸으로 빠르게 다가가기 시작.",
      ai: ["골조 전경", "쭉 다가감(끊김 없음)"], code: ["배경음 시작(베이스 펄스)"] },
    { no: 2,  start: 0.3,  end: 1.2,  cut: "A-1", screen: "다가가는 동안 가운데 보에 빨간 네모 테두리가 그려진다.",
      ai: ["계속 다가감 → 가운데 칸이 화면을 채움"], code: ["빨간 테두리(보를 따라감)", "효과음 «틱»"] },
    { no: 3,  start: 1.2,  end: 1.7,  cut: "A-2", screen: "다가온 그 화면 그대로. 위에서 쇠공이 칸 안으로 떨어진다.",
      ai: ["화면 거의 정지", "쇠공 떨어짐"], code: [] },
    { no: 4,  start: 1.7,  end: 2.2,  cut: "A-2", screen: "쇠공이 보 가운데에 닿는다. 빨간 원이 퍼지고 «누 름»이 쾅.",
      ai: ["쇠공 닿음", "먼지 조금"], code: ["빨간 원 3겹(보 윗면 원근)", "큰 낱말 «누 름» + 뒤 테두리 글자", "화면 흔들림 0.25초", "효과음 «쿵»"] },
    { no: 5,  start: 2.2,  end: 2.8,  cut: "A-2", screen: "보 아랫면이 빨갛게 깜빡인다 — «아래를 봐».",
      ai: ["쇠공 보 위에 그대로"], code: ["아랫면 빨간 깜빡임(금은 아직 없음)", "효과음 낮은 울림"] },
    { no: 6,  start: 2.8,  end: 3.6,  cut: "A-3", screen: "카메라가 이어서 조금 오른쪽으로 다가간다(초안: 거의 정면). 윗면 흰 화살표가 서로 민다.",
      ai: ["조금 오른쪽으로 다가감", "먼지가 아래층으로 흐름(초안)"], code: ["흰 화살표 →← (윗면, 휜 보를 따라감)", "라벨 «압축»"] },
    { no: 7,  start: 3.6,  end: 4.4,  cut: "A-3", screen: "아랫면에 빨간 화살표가 바깥으로 당긴다.",
      ai: ["다가감 계속"], code: ["빨간 화살표 ←→ (아랫면)", "라벨 «인장»"] },
    { no: 8,  start: 4.4,  end: 5.0,  cut: "A-3", screen: "큰 낱말 «휨». 이 마지막 화면이 클립 B 의 시작 화면이 된다.",
      ai: ["거의 정면에서 멈춤(= B 시작 화면)"], code: ["큰 낱말 «휨»"] },
    { no: 9,  start: 5.0,  end: 5.7,  cut: "B-1", screen: "같은 화면에서 이어서, 카메라 고정. 남은 먼지가 걷힌다.",
      ai: ["A 끝 화면에서 시작", "카메라 고정 · 먼지 걷힘(초안 v2: B 0–1.2초)"], code: ["압축 · 인장 화살표 유지 후 사라짐"] },
    { no: 10, start: 5.7,  end: 6.4,  cut: "B-1", screen: "쇠공 무게로 보가 가운데부터 V자로 내려앉는다.",
      ai: ["보가 내려앉으며 휨(초안 v2: B 1.2–2.0초)"], code: ["화살표 사라짐"] },
    { no: 11, start: 6.4,  end: 7.2,  cut: "B-2", screen: "화면 위에 계기판 «누르기» — 바늘이 끝까지.",
      ai: ["곧장 아래로 내려가며 올려다봄(초안 v2: B 2.0–3.5초)"], code: ["계기판(왼쪽) «누르기» 바늘 끝까지 — 숫자 없음"] },
    { no: 12, start: 7.2,  end: 8.0,  cut: "B-2", screen: "계기판 «당기기»는 바늘이 조금만. 곧이어 보 가운데에 가는 금이 생긴다.",
      ai: ["아래로 이동 계속"], code: ["계기판(오른쪽) «당기기» 바늘 조금", "금을 따라 빨간 선(희미하게)", "효과음 «빠직»"] },
    { no: 13, start: 8.0,  end: 9.0,  cut: "B-3", screen: "아랫면 가까이. 금이 위로 자라고 빨간 빛이 금을 따라간다.",
      ai: ["거의 정지", "가운데에서 금이 생겨 위로 자람(초안 v2: B 3.5초~)"], code: ["계기판 사라짐", "금 따라 빨간 네온(진하게)", "라벨 «인장 균열» + 점선"] },
    { no: 14, start: 9.0,  end: 10.0, cut: "B-3", screen: "금이 가지를 친다. 화면 가장자리가 어두워진다.",
      ai: ["금 가지 침"], code: ["가장자리 어둡게", "배경음 한 박 비움"] },
    { no: 15, start: 10.0, end: 10.8, cut: "C-1", screen: "흰 스캔선이 위→아래로 지나가며 «철근 넣은 보»로 바뀐다(같은 칸, 정면).",
      ai: ["새 시작 화면: 보 속 아래쪽 철근 2줄 · 공 없음", "천천히 다가감"], code: ["흰 스캔 전환(클립 이음 가림)", "효과음 «휘잉»"] },
    { no: 16, start: 10.8, end: 11.6, cut: "C-1", screen: "철근이 빨갛게 빛나고 치수선 · 라벨. «철 근».",
      ai: ["다가감 계속"], code: ["철근 빨간 빛", "치수선 + 라벨 «철근 — 아래쪽»", "큰 낱말 «철 근»", "효과음 «칭»"] },
    { no: 17, start: 11.6, end: 12.3, cut: "C-2", screen: "위에서 쇠공이 다시 떨어진다(초안: 12.0초 등장 · 12.45초 착지). 이번엔 보가 버틴다.",
      ai: ["쇠공 떨어짐", "휘지 않음 · 금 없음 · 먼지 조금"], code: ["빨간 원 퍼짐", "효과음 «쿵» → «텅»"] },
    { no: 18, start: 12.3, end: 13.0, cut: "C-2", screen: "빛나는 경로선이 철근을 따라 양쪽 기둥으로 흘러 내려간다.",
      ai: ["정지"], code: ["빨간 경로선(철근 → 기둥)", "효과음 «슈욱»"] },
    { no: 19, start: 13.0, end: 14.0, cut: "C-3", screen: "이어서 뒤로 빠진다(초안: 칸 하나 + 건물 윗부분까지만, 전체는 안 보임). 큰 낱말 두 줄.",
      ai: ["뒤로 빠지며 올라감"], code: ["큰 낱말 «철 근 / 콘 크 리 트» + 뒤 테두리 글자", "효과음 «쿵»"] },
    { no: 20, start: 14.0, end: 15.0, cut: "C-3", screen: "글자가 머물고 끝난다.",
      ai: ["빠지기 계속"], code: ["큰 낱말 머묾", "배경음 마지막 마디"] }
  ]
};
