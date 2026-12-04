// 해결 노트 No.001 — 일 부탁받고 '네'만 하면 손해 보는 이유 (각색된 사연)
// 대본: script.md · 장면표: scenes.json · 3D: pics/office3d.js(three.js 코드 그림, 매 프레임 움직임)
// 소리: voice/(타입캐스트 낭독 도한 · 상현) + audio/bed.wav(합성 배경음) + audio/sfx.json(합성 효과음) → audio/mix.wav
window.DATA = {
  brand: '해결노트',
  title: "일 부탁받고 '네'만 하면 손해 보는 이유",
  meta: ['해결노트', '2026.11.30', '#회사생활', '각색된 사연'],
  readTitle: true,
  hookLine: '끝까지 보면 대처법 2가지',
  syllablesPerSec: 7.7,
  gap: 0.5,
  startAt: 0.8,
  holdEnd: 1.8,
  timing: 'voice/timing.js',
  audio: 'audio/mix.wav',
  scene3d: 'pics/office3d.js',
  // 인트로: 그림 칸에 제목이 크게 박혀 있다가(낭독이 제목을 읽음) 첫 구절에서 3D 로 넘어감
  firstCard: { title: true },
  titleCard: ['일 부탁받고', "'네'만 하면", '{손해} 보는 이유'],
  summary: { text: '부탁받으면 {마감}부터 되묻기', ask: "여러분은 바로 '네' 하나요?" },
  beats: [
    { stage: 'case', text: "팀장님이 {이거 좀} 부탁해서 '네' 했는데", card: { scene3d: 2 } },
    { stage: 'crisis', who: 'other', text: '“그거 {오늘까지}였잖아?”', card: { scene3d: 3 } },
    { text: '결국 나만 {야근}함', card: { scene3d: 4 } },
    { stage: 'solve', num: 1, text: '먼저 {언제까지}인지 꼭 되묻고', card: { scene3d: 5 } },
    { num: 2, text: '{메일 한 줄}로 남겨 둬', card: { scene3d: 6 } },
    { stage: 'end', text: '그럼 {내 탓} 될 일 없음', card: { scene3d: 7 } },
    { text: '부탁받으면 {마감}부터 물어보기', card: { summary: true } },
  ],
};
