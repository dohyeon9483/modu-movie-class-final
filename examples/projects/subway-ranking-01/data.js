// 서울 지하철 노선별 하루 이용객 순위 — 숫자 · 사실은 facts.md «확인됨» 줄만.
// note: '한마디\n설명' — 첫 줄은 크게(강조색), 둘째 줄은 한 박 뒤에.
// after: 1위 공개 뒤 끝 질문 전에 한 줄씩 나오는 덧붙임(beats = 머무는 박 수).
// color: 노선 색(디자인 값, 사실 아님).
window.DATA = {
  bpm: 120,
  title: '서울 지하철 노선별 이용객 순위',
  subtitle: '2025년 · 하루 평균 · 서울교통공사 1~8호선',
  question: '서울 지하철, 사람이 제일 많이 타는 노선은?',
  ending: '내 출근길 노선은 몇 위?\n댓글로 알려 주세요',
  unit: '명',
  decimals: 0,
  man: true,   // 값을 «198만 8000명»처럼 만 단위로 읽어 보여 줌(값 자체는 그대로)
  source: '출처: 서울교통공사 2025년 수송 실적(2026.3. 발표) · 1~8호선 하루 평균 수송인원 · 1호선은 서울역~청량리 구간만',
  beats: { question: 4, lead: 2, normal: 6, top3: 7, first: 8, firstHold: 6, endHold: 6 },
  items: [
    { rank: 1, name: '2호선', value: 1988000, color: '#00a84d', note: '압도적 1위, 2호선\n하루 198만 8000명이 타요', fx: { type: 'count', label: '하루 평균' } },
    { rank: 2, name: '5호선', value: 953000, color: '#996cac', note: '역이 무려 56개!\n게다가 한강 밑을 두 번이나 지나가요', fx: { type: 'under', river: '한강', count: 56, countLabel: '개 역', times: '한강 밑 × 2' } },
    { rank: 3, name: '7호선', value: 856000, color: '#747f00', note: '서울 · 경기 · 인천 3관왕\n의정부 장암부터 인천 석남까지 달려요', fx: { type: 'regions', regions: ['경기', '서울', '인천'], from: '의정부 장암', to: '인천 석남' } },
    { rank: 4, name: '3호선', value: 818000, color: '#ef7c1c', note: '4호선을 2만 1000명 차이로 제쳤다\n동호대교 위로 한강을 건너는 노선', fx: { type: 'bridge', bridge: '동호대교', river: '한강' } },
    { rank: 5, name: '4호선', value: 797000, color: '#00a5de', note: '갑자기 불이 어두워졌다면?\n남태령~선바위 사이, 전기 방식이 바뀌는 구간이에요', fx: { type: 'dark', a: '직류 1500V', b: '교류 25000V', a2: '남태령', b2: '선바위' } },
    { rank: 6, name: '6호선', value: 522000, color: '#cd7c2f', note: '6호선에도 고리가 있다?\n응암역 근처는 한 방향으로만 빙 돌아요', fx: { type: 'loop', loop: '응암순환', end: '신내', dir: '한 방향으로만 ↻' } },
    { rank: 7, name: '1호선', value: 431000, color: '#0052a4', note: '1호선이 이거밖에 안 된다고?\n서울역~청량리 구간만 센 숫자라 그래요', fx: { type: 'segment', a: '서울역', b: '청량리', mid: '이 구간만 집계', out: '나머지 1호선 구간은 이 숫자에 없음' } },
    { rank: 8, name: '8호선', value: 327000, color: '#e6186c', note: '꼴찌지만 귀여운 사정이 있어요\n열차 한 대가 6칸뿐인 노선', fx: { type: 'cars', n: 6, label: '한 편성 6칸' } },
  ],
  after: [
    { text: '2위 + 3위를 합쳐도 못 이겨요\n5호선 + 7호선 = 180만 9000명', beats: 6, fx: { type: 'sum', a: '5호선', b: '7호선', c: '2호선', gap: '17만 9000명 차이' } },
    { text: '깜빡 졸면 한 바퀴 더 돌아요\n고리 모양 순환선 · 한 바퀴 약 90분', beats: 6, fx: { type: 'circle', center: '약 90분', sub: '한 바퀴', stations: 43, side: '본선 43개 역' } },
    { text: '10명 중 3명은 2호선\n1~8호선 이용객의 29.7%', beats: 6, fx: { type: 'people', n: 10, k: 3, label: '29.7%' } },
  ],
  endFx: { type: 'badges' },
  // 낭독(tts/voice, 다은)에 맞춘 시각 — times.json 에서 옮김. 있으면 beats 대신 이 시각을 쓴다.
  times: {"board": 2.5, "rev": {"8": 3.27, "7": 7.77, "6": 13.46, "5": 17.21, "4": 23.89, "3": 29.54, "2": 33.77, "1": 39.54}, "after": [42.0, 45.0, 48.75], "end": 52.5, "dur": 57.0},
};
