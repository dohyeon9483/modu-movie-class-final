// AXON 썰 광고 — 커뮤니티 글 형식(검은 바탕). 칸 설명은 .claude/skills/format-community-post/templates/data.js 맨 위.
// 3D 장면: pic.three = 'cups'(from · to · at · gap) 또는 'chat'(step) — pics/axon3d.js
// 이 프로젝트에서 더한 칸: layout(picY · picH) · otherName(친구 이름표) · pic.crop · pic.box(원본 비율 좌표) · icon 'coffee'
// 커뮤니티 이름 «카페인 생존기 게시판»: 2026-11-30 검색에서 같은 이름의 서비스 없음(«밤샘수다» · «라운지»는 실제 서비스가 있어 뺐다)
window.DATA = {
  community: '카페인 생존기 게시판',
  title: '맨날 커피만 먹는 사람 주목!',
  readTitle: true,
  author: '새벽세시퇴근러',
  when: '어제 02:14',
  otherName: '친구',
  // 낭독 목소리(타입캐스트 ssfm-v31) — 나(제목 · who: me) = 도윤, 친구(who: other) = 현준. 아직 만들지 않음(견적 · 승인 뒤)
  voices: { me: { name: '도윤', id: 'tc_6a6194d59eea84806aea652c' }, other: { name: '현준', id: 'tc_6a3350f8e5a50a4abe948fa8' } },
  syllablesPerSec: 9,
  gap: 0.15,
  perPage: 2,
  holdEnd: 1.5,
  timing: 'voice/timing.js',
  audio: 'audio/mix.wav',   // 낭독 + 배경음악 + 효과음(make_sound.py). 낭독만 들으려면 이 줄을 지운다
  layout: { picY: 462, picH: 1050, capY: 1590, capSize: 62 },
  colors: {
    bg: '#0b0b0f', head: '#1c1c24', headInk: '#ffffff', title: '#ffffff', meta: '#8b8f9a', rule: '#2a2a33',
    ink: '#e8e8ee', me: '#ffffff', other: '#4d7cff', otherBg: 'rgba(77,124,255,.16)', em: '#ffd23f',
    num: '#2f5bff', picBg: '#16161d', picInk: '#6f7686', adBg: 'rgba(40,40,48,.92)',
  },
  ad: { label: '광고', inline: '꾸민 사연 · 가상 제품' },   // 하단 고지 띠는 뺐다(사용자 요청). 가상 제품 · 꾸민 사연 표시는 작성자 줄 오른쪽에 작게
  firstPic: { three: 'cups', from: 1, to: 1 },
  lines: [
    // ② 누가 커피를 마시나
    { who: 'me', text: '나도 하루 {서너 잔}이 기본이었음', pic: { three: 'cups', from: 1, to: 4, at: .15, gap: .3 } },
    { who: 'me', text: '밤새 랭크 돌리는 {게이머}도', pic: { src: 'pics/11_게이머.jpg', focus: [0.66, 0.4], zoom: 1.35 } },
    { who: 'me', text: '마감에 쫓기는 {직장인}도', pic: { src: 'pics/10_밤샘책상.jpg', focus: [0.5, 0.5], zoom: 1.35 } },
    { who: 'me', text: '새벽에 {운동}하는 사람도', pic: { src: 'pics/09_새벽운동.jpg', focus: [0.6, 0.5], zoom: 1.35 } },
    { who: 'me', text: '다들 {커피}로 버티는 중', pic: { three: 'cups', from: 4, to: 4 } },
    // ③ 그런데
    { who: 'me', text: '그런데 친구가 {카톡}으로 이렇게 물어보는 거임!', pic: { three: 'chat', step: 'typing' } },
    { who: 'other', text: '“그 커피, {카페인 몇 mg}인지 알아?”', pic: { three: 'chat', step: 'ask' } },
    { who: 'me', text: '“{몰라}…”', pic: { three: 'chat', step: 'dunno' } },
    { who: 'other', text: '“매장 · 사이즈마다 달라서 {감으로} 마시는 거야”', pic: { three: 'chat', step: 'guess' } },
    { who: 'other', text: '“더 {확실하게} 챙기는 방법이 있어”', pic: { three: 'chat', step: 'better' } },
    // ④ 에너지 드링크
    { who: 'other', text: '“바로 {에너지 드링크}!”', pic: { src: 'pics/05_따는손.jpg', focus: [0.5, 0.42] } },
    { who: 'other', text: '“캔에 {고카페인 함유}가 딱 적혀 있고”',
      pic: { src: 'pics/01_정면_검정.jpg', crop: [0.22, 0.7, 0.78, 1.0], focus: [0.49, 0.86], box: [0.38, 0.871, 0.523, 0.897] } },
    { who: 'other', text: '“{355mL} 한 캔, 양이 딱 정해져 있어”',
      pic: { src: 'pics/01_정면_검정.jpg', crop: [0.22, 0.7, 0.78, 1.0], focus: [0.49, 0.86], box: [0.534, 0.871, 0.605, 0.897] } },
    { who: 'me', text: '그래서 요즘 커피 대신 {AXON} 한 캔', pic: { src: 'pics/08_쥔손.jpg', focus: [0.5, 0.58] } },
    { who: 'me', text: '취향대로 {블루 · 레드 · ZERO}', pic: { src: 'pics/06_세가지맛.jpg', focus: [0.5, 0.6] } },
    { who: 'me', text: '오늘 몫은 {한 캔}이면 끝', pic: { src: 'pics/05_따는손.jpg', focus: [0.5, 0.25] } },
  ],
};
// 낭독 스크립트(format-solve-note/scripts/typecast_tts.py)는 beats 를 읽는다 — 글 줄과 같은 순서로 넘겨 준다(화면은 lines 만 씀)
window.DATA.beats = window.DATA.lines.map(l => ({ text: l.text.replace(/[“”]/g, ''), who: l.who || 'me' }));
