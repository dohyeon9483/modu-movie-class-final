# AI 건축 · 과학 설명 쇼츠 만드는 법 — 자료 조사 (2026-12-02)

조사는 두 차례 했다. 유튜브는 **설명란 · 챕터 · 조회수만 읽었고 영상 본편은 보지 않았다**. Reddit 은 접근이 막혀 **확인하지 못함**. 조회수는 2026-12-02 에 본 값.

## 1. 신비한 건축사전 스타일을 다룬 한국어 유튜브

| 제목 / 채널 / 올린 날 / 조회 | 설명란에 적힌 흐름 | 주소 |
|---|---|---|
| 떡상하는 AI 건축 쇼츠 10분만에 만드는 법 / 조팀장의 AI 공략집 / 2026-09-06 / 18.7만 | 클로드 스킬 주제 10개 → 대본 → 팩트체크 → 타입캐스트 → 이미지 없이 Flow 영상 → 크레딧 절약 팁 · (주장) 조회 300~500만 | https://www.youtube.com/watch?v=08mQWvc3rgc |
| 공학 쇼츠는 이렇게 만들 수 있습니다 (ft. 구글 플로우, 코덱스) / 라이프3.0픽처스 / 2026-08-13 / 9.9만 | 음성 길이 먼저 확정 → **인포그래픽 없는 키프레임** → 같은 이미지에 인포그래픽 입힌 판 → **두 장으로 영상** → 클립 순서 맞추기 → Gemini 음성(Achird) · MD 파일 배포 | https://www.youtube.com/watch?v=xRed28mz4-s |
| 조회수 폭발 AI 건축 쇼츠 만드는 방법 / 카메라를 멈추지마 + AI / 2026-08-16 / 3.7만 | 제미나이 · 클로드로 컷별 프롬프트 → Flow(Omni Flash) → ElevenLabs → CapCut · **모든 컷에 «공통 앵커» 문구**(아이소메트릭 디오라마 · 단면 · 빨간 지시선), 컷마다 앵글 · 샷 크기만 바꿈 · 대본 = 역설 첫 문장 → 과거 문제 → 숫자 든 해결 시도 → 2차 위기 → 반전 | https://www.youtube.com/watch?v=ReUyaMDGj9o |
| 구글 플로우로 신비한 건축사전 영상 1,000원에 만드는 방법 / AI에 진심 / 2026-08-14 / 3.2만 | GPTs 대본 → 타입캐스트 → Flow → 비용 정산 | https://www.youtube.com/watch?v=6FYfDgr-EIo |
| 신비한 건축사전은 이렇게 만들어집니다 / 내가사는세상 / 2026-08-16 / 2.9만 | (역추론) 힘은 프롬프트가 아니라 **제작 체계**: 대본 검증 · 근거↔주장 팩트 검증 · 생성 영상 점검(길이 · 연속성) · 사람 확인 | https://www.youtube.com/watch?v=81qhGfVXy7k |
| 구독자 82만 AI 채널, 신비한 건축사전은 어떻게 만들어질까 / 라오니 / 2026-11-10 | 대본 틀 고정 · 장면 단위 생성 · AI 목소리 · 말에 맞춰 자름 (도구는 추정이라고 밝힘) | https://www.youtube.com/watch?v=R8_PFnsTgpo |
| 제미나이 옴니 플래시 사용법 / 최건TV / 2026-06-07 | 베이스 → 일관성 잡기 → 한 겹씩 대화형 편집 → 마무리 | https://www.youtube.com/watch?v=uJ6Ye30e7yg |

## 2. 글 · 영어 자료

- 워프센스 «AI 건축 쇼츠 만드는 방법» (2026-08-18, 본문 읽음): 30초 대본 · 장면 5~6개 → Flow 에서 **장면당 2개 생성 후 고름** → ElevenLabs → CapCut, 낭독을 먼저 깔고 맞춤, 자막은 굵은 고딕 + 외곽선 — https://worpsense.com/ai-건축-쇼츠-만드는-방법-구글-플로우·elevenlabs·캡컷-실전/
- digitalmarketer «신비한 건축사전 같은 건축 쇼츠 만들기» (2026-08-31, 본문 읽음): Flow · Omni Flash 1.2 · 9:16 · 10초 · 720p, 한 프롬프트에 4장면. «no text» 를 넣어도 한글 라벨이 깨짐(«수위 상승»→«4위 상승») → **한글은 편집에서** — https://www.digitalmarketer.co.kr/insights/google-flow-gemini-omni-architecture-shorts
- GPTers Antigravity × Remotion (2026-06-09): Gemini 이미지 → Veo 영상, 자막 · 배너는 Remotion 코드, 틀과 `scenes.json` 분리 — https://www.gpters.org/media/post/just-like-popular-youtube-aKCXBXrq42IvLEF
- Tool Drop «NotebookLM + Gemini Skills: AI 3D Shorts System» (2026-11-15, 15.6만, 설명 읽음): 장면 지도 + 장면 사이 이음매(exit seams) 설계, 8초 × 5클립 — https://www.youtube.com/watch?v=SqhlcILbZ1s
- Google Veo 3.1 프롬프트 가이드(2025-10-16): 참조 이미지로 일관성, **첫 · 끝 프레임**, 시간 나눈 프롬프트 `[00:00-00:02]` — https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-veo-3-1
- 카메라 신뢰도(개인 블로그, 2026-07-26): push-in · tracking 이 가장 안정, orbit · crane 불안정 — https://wan27.org/blog/veo-3-1-prompt-guide
- 움직이는 화면에 라벨 붙이기: DaVinci Fusion Tracker(invideo FAQ, 2026-07-27), AE 3D Camera Tracker, OpenCV 광학 흐름, CoTracker(https://github.com/facebookresearch/co-tracker), Roboflow 호모그래피(https://trackers.roboflow.com/latest/api/motion/) · AI 영상 전용 추적 튜토리얼은 못 찾음
- video_explainer(2026-05-08): **음성 먼저 → 낱말별 시각으로 장면 길이**, 낱말 나오는 순간 강조, Remotion 렌더 — https://starlog.is/articles/ai-dev-tools/prajwal-y-video-explainer

## 3. 여러 자료가 공통으로 말하는 것

| 방법 | 말한 곳 수 | 우리 계획에 |
|---|---|---|
| 대본 → AI 로 장면별 프롬프트 | 7 | prompts.md |
| 낭독 먼저, 길이 확정 뒤 편집은 말에 맞춤 | 5 | 만드는 순서 2번(낭독 먼저) |
| 모든 컷에 같은 스타일 문구 · 참조 이미지 | 5 | 공통 꼬리말 + A_start 를 참고 이미지로 |
| 키프레임 이미지 먼저 → 이미지→영상(첫 · 끝 프레임) | 5 | 시작 화면 3장 (끝 프레임은 아래 «더할 것») |
| 팩트체크 단계 | 4 | plan.md «확인 필요» → fact-sheet 로 |
| 장면당 여러 개 뽑아 고름 · 비용 계산 | 4 | 360p 초안 단계 |
| 글자는 생성 뒤에 따로 얹고 자막 검수 | 4 | 글자 · 빨강 전부 코드 |

## 4. 조사 뒤 우리 계획에 더할 것

1. **라벨 자리를 먼저 정한 키프레임**: 깨끗한 시작 이미지 위에 코드 그래픽 자리를 먼저 그려 본 뒤 클립을 뽑는다 → 카메라를 «고정 / 느린 밀어 넣기»로 제한해 자리 유지.
2. **끝 프레임 지정**: Omni API 가 끝 프레임을 받는지 **확인하지 못함** — 된다면 컷 사이 이음매(다음 클립 시작 = 앞 클립 끝)에 쓴다.
3. **좌표 추적**: 많이 움직이는 컷만 OpenCV/CoTracker 로 점을 따라 `anchors.json` → `render(t)` 가 읽음.
4. **후보 2개**: 360p 초안에서 클립마다 2개씩 뽑아 고르면 초안 비용이 2배($0.70).
5. **팩트 검증**: «압축에 강 · 인장에 약» 문장을 fact-sheet 로 출처와 묶은 뒤 낭독 생성.
