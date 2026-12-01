# 어제의 성채 / Yesterkeep — Game Off 2026 제출 준비

> **2차 점검 2026-11-27** (Claude, 예약 실행 `yesterkeep-submit-prep-1127-2`). 맨 위 이 장이 지금 상태다. 아래 0~4장은 11/12 1차 점검·11/15 문구 기록(지난 기록).
> 잼에 내는 것은 **로그라이크판**(13방 튜토리얼 + 3층 + 성채지기 런), 예비판은 태그 `jam-safe-1113`.

## 🔁 마감 전 통판 점검 (2026-12-01 17:30 KST) → 고친 빌드를 itch에 올림 (20:02 KST)

- 제출한 11/27 빌드로 첫 메뉴 → 세 층 → 성채지기 승리 → 끝 화면까지 **이어서 한 판 완주**(16방, 맞음 6, 오류 0). 막힘·진행 불가 버그 없음.
- 찾은 7가지를 고친 새 zip: `build/itch/yesterkeep-web.zip` (5,576,421바이트, 12/1 17:25). 11/27 zip은 `build/prev-1127/`에 남겨 둠. 자세한 내용은 `devlog/log.md` 12/1 저녁.
- **20:02 KST에 개발자님 말씀("올려 줘")으로 itch의 zip을 바꿨다**: 업로드 20862899 → **20990185**, "played in the browser" 다시 체크, 저장(Public 그대로, 1280×720, 전체 화면 단추). 확인: 공개 페이지 200, CDN `html-classic.itch.zone/html/20990185/`의 코드 파일 66개가 `build/itch/web`과 같음(index.html은 itch가 넣은 스크립트 한 줄만 다름), 개발자님 Chrome에서 메뉴 → 런 → 층 입구("Landing") → 지도(아이콘 가운데) → 첫 방 → Esc까지 콘솔 오류 0(시험 저장은 지움). 잼 출품 페이지 200, 목록 599개 중 있음.

## ✅ 제출 완료 (2026-12-01 13:16 KST)

개발자님이 "제출좀 해줘"라고 해서 Claude가 개발자님 Chrome(이 PC)에서 눌렀다.

- **itch 페이지 Public**: https://xmflrtm2.itch.io/yesterkeep (로그인 없이 200, 11/27 14:43에 올린 zip 그대로, 업로드 20862899)
- **잼 제출**: https://itch.io/jam/game-off-2026/rate/5456952 (마감 17시간 20분 전, 로그인 없이 200)
- 폼 값: Project Yesterkeep · 저장소 https://github.com/xmflrtm2/yesterkeep · 2-2 설명(유물 29·축복 9·저주 6) + "The UI icons are drawn in code written with Claude." · AI usage 6칸(Code · Art · Music · Writing · Game design · Testing) · Extent "A lot - AI played a major role"
- 공개 전 확인: itch CDN 빌드를 실제로 켜서 메뉴 → 튜토리얼 첫 방 → 시대 전환(L) → Esc 일시정지. 런은 다시 하지 않음(코드가 11/27과 같음).
- 공개 목록(entries.json)은 캐시라 바로 뜨지 않는다.
- 투표 기간(12/2 06:37 ~ 2027-01-01)에는 치명적 버그만 고치고 메모를 남긴다. 잼 폼 글은 "Edit this submission"으로 마감 전까지 고칠 수 있다.

## 재확인 (2026-11-29 16시, 늦게 실행된 예약 `yesterkeep-submit-prep-1127`)

- **아직 제출 전**: 잼 공개 출품 목록 390개에 Yesterkeep 없음, https://xmflrtm2.itch.io/yesterkeep 는 로그인 없이 404(비공개). 저장소는 공개(200), main = origin/main.
- 마감·규칙 그대로: 제출 마감 2026-12-01 21:37 UTC = **12/2 06:37 KST**.
- 게임·zip은 11/27판 그대로(zip 178파일 = build/itch/web, 쥐 버그 수정 들어 있음). `release_check` 3번: 매번 13/13·콘솔 오류 0·404 0·첫 로딩 5.03MB, 번역 영어 빠짐 0, `t3_check` 29/29. 성채지기 봇은 판마다 다르다: 맞음 9·쓰러짐 1 / 3 / 4 (11/27은 2).
- 직접 플레이(play_server, 올린 빌드와 같은 폴더, 짧게 1판): 첫 메뉴 → 바로 런 → 1층 지도 → 퍼즐 '가시 회랑' 첫 방까지. Esc 일시정지, 벽 구석에서 Shift·J 25번 연타(모래만 바닥나 오늘로 끌려옴), 새로 고침 → 이어하기(하트 5·모래 1 그대로), 휴대폰 크기. 오류 0. 런 끝까지는 다시 하지 않음(11/27에 2판, 코드 변화 없음).
- README에 로그라이크 반영(11/28 몫이 빠져 있던 것).
- Chrome 확장이 연결돼 있지 않아 itch 초안 화면은 다시 열어 보지 못함. 잼 제출 폼(로그인 필요)도 11/27 확인이 마지막.

## 2차 점검 (2026-11-27)

**한 줄:** 11/29 제출 가능. 막힌 것 없음. itch 프로젝트 **초안(Draft)** 을 만들어 두었다 — 남은 것은 개발자님의 확인 → Public 전환 → 잼 Submit.

### 잼 규칙 재확인
잼 페이지·제출 폼·FAQ 글(11/27 다시 읽음)이 0장과 같다: 마감 **12/2(수) 06:37 KST**, 공개 GitHub 저장소 필수, AI 허용(폼에서 공개), 투표 중엔 치명적 버그만. 폼 칸도 같다(Project · GitHub repository URL · Game description · Theme interpretation · AI usage 8개 · Extent 5단계). FAQ에 새로 생긴 답: 팀원은 Edit game → More → Admins로 추가.

### 자동 점검 (11/15와 비교)

| 항목 | 11/27 | 11/15 |
|---|---|---|
| itch 빌드 `release_check` (영어 헤드리스) | ✅ 콘솔 오류 0 · 404 0 · 대소문자 0 · 기본 언어 en · 처음 메뉴 확인 · 번역 빠짐 0 | 같음 |
| 튜토리얼 13방 봇 | ✅ 13/13 (성채지기 35.3초, 피해 2) | 13/13 |
| 첫 로딩 / 전체 | **5.03MB** (161파일) / 8.35MB | 5.03 / — |
| itch zip | 5.32MB (178파일) | 5.03(빌드) |
| T3 조각 점검 `t3_check.py` | ✅ **29/29** | 29/29 |
| T2 의도 풀이 `t2_check.py solve` | ✅ **24/24** (문지기 쌍둥이·여왕 포함) | — |
| T2 방 오류 `t2_check.py errors` | ✅ 40줄 오류 0 | 40방 오류 0 |
| T2 게으른 봇 (spam·circle·beat11, 45초) | ✅ **0/72** 깸 | — |
| T4 늦게 선 경비 모래 `t4_latecheck.py` | ✅ 4명 처치 → 모래 +4 | — |
| T4 연타 봇 (rooms spam, 유물 없음) | 36판 중 깬 것: 튜토리얼 '첫 암살'(원래 쉬운 방)·T4 시험장(런에 안 나옴)뿐 / pair·outpost·golem·backtoback 0 | spam 1/8 |
| T4 보스 연타 봇 | 43초에 이기지만 **쓰러짐 1 · 맞음 9** — 런에선 하트 5라 죽음. 보스만 따로 도는 시험이라 이어서 쳤을 뿐 | — |
| 번역 `lang/check.py` | ✅ 135문구, 영어 빠짐 0 | 111 → 135 |
| 쥐·거미 고친 뒤 다시 (`t2_check` 쥐 방 3개) | ✅ 풀이 3/3, 게으른 봇 0/6 | — |

### 직접 플레이 (11/27, Claude)
- 도구: itch 빌드를 그대로 띄운 헤드리스 크롬 + 실제 키 입력(`tools/play_server.py`를 빌드 폴더로 돌림, 생각하는 동안 세상 멈춤), 그리고 개발자님 Chrome에서 itch 초안 임베드·itch CDN 빌드를 직접 열어 확인.
- 판수·시간: 튜토리얼 4방(다리·창살·레버·첫 암살) + **런 2판** + 이상하게 하기·휴대폰 크기. 실제 걸린 시간 약 1시간 40분(생각 시간 포함). 게임 시간은 런 1이 3분 48초.
- **런 1 (시드 682588):** 1층 5방 전부(사냥개+뿌리 다리, 가라앉은 열쇠, 상점, 보물, **쌍둥이 간수 하트 손실 0**) → 2층 4방(0.7초의 다리, 석궁 아래의 태엽, 망령이 지키는 거울, 상점) → **거미 여왕에서 쓰러짐**(여왕 3칸 중 2칸 깎고 1칸 남김). 지난 방 9, 쓰러뜨린 적 12, 기억 +16. 성채지기까지는 못 갔다(11/15에 직접 이긴 기록은 있음).
- **런 2:** 저주 고르기 창 확인 → 첫 방에서 일부러 대충(오른쪽으로 돌진하며 J·Shift 연타) → **7초에 하트 3개 잃고 적 0** — 대충 하면 안 깨진다.
- 이어하기: 런 도중 새로 고침 → "이어하기 · 2층 입구 · 하트 5 · 모래 15" 정확. 처음 접속 메뉴(튜토리얼부터/바로 런) 정상.
- 이상하게 하기: Shift 9연타·J 연타·구르기 연타(오류 0), 창 800×500·휴대폰 390×844·844×390("이 게임은 키보드가 필요해요"), 10초 가만히(변화 없음), 실제 창에서 Esc 일시정지 카드 정상.
- 느낌: 처음 30초(다리 → 창살 → 레버 → 첫 암살)는 규칙이 하나씩 늘어 이해가 쉽다. 런 퍼즐 방들(뿌리 다리·회전 다리·태엽·거울)은 "어제 한 일 → 오늘 결과"가 분명해서 재미있다. 2층 문지기 여왕은 덮치기 조준이 마지막 0.25초에 고정된다는 걸 모르면 일찍 피해도 맞는다 — 안내 문구("옆으로 비키면 등이 열려요")는 있음.

**찾아서 고친 것**
1. **쥐·새끼 거미가 시대를 넘어 계속 무는 버그**(`src/ext/t2/beasts.js`): 쥐가 물던 중에 어제로 가면 쥐는 멈추는데 `biting` 표시가 굳어서, 어제에서도·멀리서도 1.1초마다 하트가 깎였다. 거미 여왕 방에서 어제로 피해 서 있는데 하트 5 → 2. 이제 지금 시대에서 실제로 붙어 있는(0.65m 안, 기절 아님) 쥐만 문다. 고친 뒤 같은 방을 다시 해서 어제에서 하트가 그대로인 것 확인, T2 쥐 방 풀이 3/3·게으른 봇 0/6. (쥐 둥지 방에도 같은 문제가 있었을 것)
2. `tools/readme_compose.py`·`readme_shots.py`가 불러오기만 해도 실행되던 것 → `if __name__ == "__main__"`로 막음(새 도구가 불러 쓰다 README 배너를 덮어썼다가 git에서 되돌림).

**고치지 않고 남긴 것** (크지 않음)
- 튜토리얼을 중간에 닫으면 다시 1번 방부터(방별 최고 기록만 저장). 13방이라 다시 하기 부담 — 고치려면 튜토리얼 이어하기를 넣어야 함(개발자님 판단).
- 망령: 고리가 덜 찬 채 넘어오면 안 흩어지는데(연타 방지), 첫 시도엔 왜 안 됐는지 잘 안 보였다.
- 저주 고르기 창 뒤 HUD에 지난 판 "적 10/12 · 모래 1.1초"가 고르기 전까지 남아 보인다(창을 닫으면 바로 바뀜).
- 레버·제단의 E는 1.7m 안에서만 된다 — 칸 가운데서 누르면 안 되고 한 걸음 더 붙어야 함("E …" 안내가 뜰 때 누르면 됨).
- 파이어폭스·사파리·저사양 PC는 못 해 봄.

스크린샷: `devlog/shots/2026-11-27-play/`(p01~p63: 첫 메뉴·튜토리얼·런 1·여왕 버그 p54·쓰러짐 p57·런 2·휴대폰), `devlog/shots/2026-11-27-release-check/`, `devlog/shots/2026-11-27-itch-draft/`.

### itch 페이지 그림 (영어 화면)
- 커버 `store/cover.png` 630×500 — 같은 방 어제|오늘 사선 + 제목 + "Shift the keep. The era you leave freezes."
- 스크린샷 `store/shots/` 1280×720, 올린 순서: 01 어제의 멈춘 사냥개(뿌리 방) · 02 쌍둥이 간수(멈춘 형의 등 뒤) · 03 1층 지도 · 04 유물 고르기(저주 카드 포함) · 05 성채지기. 레버·창살만 보이는 장면, 한국어 화면은 뺐다.
- 다시 만들기: `py -I tools\store_shots.py <dir>`(헤드리스 크롬, 영어, 시드 고정, 빌드 폴더) → `py -I tools\readme_shots.py <raw> banner_past banner_now` → `py -I tools\store_compose.py <raw> <dir>`.

### itch 초안 (11/27 만듦)
- 편집 페이지: https://itch.io/game/edit/5456952 · 페이지: https://xmflrtm2.itch.io/yesterkeep (**Draft** — 개발자님만 보임. 남에게 보일 비밀 링크는 편집 화면 맨 위 "Secret URL")
- 채운 것: Title Yesterkeep · URL yesterkeep · 한 줄 소개(2-1) · Games / **HTML** · zip `yesterkeep-web.zip`(쥐 버그 고친 빌드) "played in the browser" ✅ · 임베드 1280×720 · Fullscreen button ✅ · Mobile friendly ❌ · **In development** · **No payments** · 본문(2-1 Description + Controls 표 + Credits + AI 문장) · Genre Action · 태그 10개(roguelike, stealth, time-travel, assassin, procedural-generation, top-down, dungeon, 3d, threejs, github-game-off) · AI 공개 Yes: Code·Text·Sounds ✅, Graphics ❌ + 설명 문장 · 커버 · 스크린샷 5 · 테마 Screenshots = Sidebar · Community Comments(기본).
- 저장 뒤 확인: 초안 페이지 Run game → 개발자님 Chrome에서 첫 화면 "클릭해서 시작" 표시, itch CDN 빌드(html-classic.itch.zone)를 따로 열어 메뉴 → 튜토리얼 첫 방 → Shift → Esc 일시정지까지, 콘솔 오류 0.
- 하지 않은 것(허락 범위 밖): Public 전환, 잼 Submit, 약관·동의, 결제 설정.

### 11/29까지 남은 일

**개발자님 몫**
1. **itch 초안 확인 → Public 전환 → 잼 Submit** (초안 페이지에서 한 판 · 전체 화면 버튼 · 소리 확인 → Edit game 맨 아래 Visibility를 Public → Save → https://itch.io/jam/game-off-2026 → Submit your project → 2-2 표대로 → Submit)
2. 잼 폼 AI usage의 "Art / graphics" 칸 결정(UI 아이콘 83개를 AI가 코드로 그림 — 켜기 추천). itch 초안은 Graphics ❌ + 설명 문장에 "UI icons are drawn in code"로 적어 둠
3. (선택) 튜토리얼 이어하기 넣을지
4. 제출 뒤 잼 목록(itch.io/jam/game-off-2026/entries)에서 열리는지 확인

**Claude 몫**
- ~~README에 로그라이크(지도·적·유물·모래) 반영~~ 완료 (11/29)
- 개발자님이 고르면 튜토리얼 이어하기 / 남은 작은 것들
- 빌드를 바꾸면 `build_itch.py` → `release_check.py` → itch에서 같은 이름 zip 다시 올린 뒤 "played in the browser" 다시 체크
- 12/1 12:00 예약 `game-off-final-check-1201`이 제출 여부 확인

마감까지: 11/27 14:53 기준 **4일 15시간 44분** (12/2 06:37 KST).

---

## (지난 기록) 1차 점검 머리말

> **1차 점검 2026-11-12** (Claude). 11/27 14:00 예약 실행 `yesterkeep-submit-prep-1127`이 이 파일을 다시 점검해 고쳐 쓰고,
> 12/1 12:00 `game-off-final-check-1201`이 제출 여부를 확인한다. 개발은 11/29까지 이어질 수 있으니 숫자는 그때 다시 잰다.
> **11/15: 잼에 내는 것은 로그라이크판**(13방은 처음 한 번 하는 튜토리얼, 그 뒤 3층 + 성채지기 런). 13방만 있는 판(태그 `jam-safe-1113`)은 로그라이크가 늦을 때의 예비판이다.
> 2장 문구는 11/15에 로그라이크 기준으로 다시 썼다. 1장 표는 11/12(로그라이크 전) 측정이고, 11/15 합친 판 숫자는 튜토리얼 13/13 · T3 29/29 · T2 40방 오류 0 · 시드 10개 327방 오류 0 · 첫 로딩 5.36MB(itch 빌드 5.03MB).

## 0. 잼 규칙 재확인 (2026-11-12, itch.io/jam/game-off-2026 + FAQ 글)

| 항목 | 지금 페이지 | 메모(game-off-2026-jam)와 |
|---|---|---|
| 마감 | 2026-12-01 13:37 PST = **12/2(수) 06:37 KST**. 11/12 17시 기준 19일 13시간 남음 | 같음 |
| 필수 | 공개 GitHub 저장소 + itch 잼 제출. "GitHub에 올린다고 자동 제출되지 않음" | 같음 |
| 저장소 | 공개면 됨, 라이선스 자유(제한적도 OK), 커밋 한 번이어도 OK, 유료 에셋은 빼고 README에 적으면 됨 | 같음 |
| AI | 코딩·에셋 생성 모두 허용, **제출 때 공개**, 점수·자격에 영향 없음 | 같음 |
| 11월에 시작 | 대부분의 개발이 11월 안. 예전 게임에 조금 손댄 것은 안 됨 | 같음 (11/9 시작) |
| 투표 기간 | 12/2 ~ 2027-01-01 13:37 PST. 이 동안은 치명적 버그만 고치고 메모 남기기 | 같음 |
| 평가 | Overall · Gameplay · Graphics · Audio · Innovation · Theme interpretation | 같음 |
| 제출 폼 칸 (itch.io/jam/417834/add-game) | Project(내 itch 프로젝트 고르기) · **GitHub repository URL**(필수) · **Game description**(필수, 여러 줄) · **Theme interpretation**(필수, 한 줄) · **AI usage**(필수, 복수 선택 8개) · **Extent of AI usage**(필수, 5단계 중 하나) | 메모보다 자세함 → 아래 2장에 칸마다 문구 |

참고: 잼 본문 예시에 "두 겹친 현실을 오가는 퍼즐 플랫포머(무너진 다리가 다른 세계엔 있다)"가 그대로 나온다. 비슷한 출품작이 많을 테니 페이지 첫머리는 **떠난 시대가 멈춘다 + 잠입 암살 액션**으로 연다.

## 1. 1차 점검 결과 (2026-11-12)

점검 방법: `py -I tools\build_itch.py` → `py -I tools\release_check.py build\itch\web` (헤드리스 크롬, 영어 브라우저, 빌드 폴더 그대로).
방 풀이는 `src/dev/clear-all.js`(실제 키 입력, 순간이동 없음). 결과 JSON은 `build/itch/release-check.json`.

| 항목 | 결과 | 숫자 |
|---|---|---|
| 콘솔 오류 | ✅ 0 | 헤드리스에서만 나는 소리 자동재생 경고·favicon 1150건은 따로 셈 |
| 빠진 파일(404) | ✅ 0 | 117개 요청 |
| 파일 이름 대소문자 | ✅ 0 | itch CDN은 대소문자를 가린다(윈도우는 안 가림) |
| 기본 언어 | ✅ 영어 | 영어 브라우저 → English, 제목 "Yesterkeep". 한국어 브라우저만 한국어, 그 밖의 언어는 영어 |
| 번역 빠짐 | ✅ 0 | `lang\check.py` 111개 문구 중 영어 0 빠짐 + 플레이 중 실제로 뜬 문구 0 빠짐 |
| 방 13개 끝까지 | ✅ 13/13 | 경보 0, 피해 0(보스 방만 1). 아래 표 |
| 첫 로딩 | ✅ 12.93MB → **5.83MB** / 목표 6MB | 11/12 저녁 용량 줄이기(`tools/web_pack.py`) 뒤. 115개 파일. 골렘·보스 모델은 첫 방 뒤 백그라운드 |
| 전체 | ✅ 14.94MB → **7.89MB** / 목표 15MB | 풀린 빌드 15.13 → 7.92MB, zip 10.75 → 5.13MB, 123개 파일. 줄인 뒤에도 13/13 통과·오류 0 (NOTES.md "용량 줄이기") |
| 안 쓰는 파일 | 4개, 0.16MB | 깃발 02, 가시 05, 텍스처 2장 — 빼도 되지만 작음 |
| Fab 에셋 | ✅ | 빌드 zip에 111개 들어감, 저장소(origin/main)에는 0개, `.gitignore` 확인 |
| 저장소 | ✅ | https://github.com/xmflrtm2/yesterkeep 공개, main = origin/main(보스 커밋 af0bf26·9ad2a4d까지 push됨) |

| 방 | 어제 초 | ★★★ 기준 | 경보 | 피해 |
|---|---|---|---|---|
| bridge 무너진 다리 | 1.77 | — | 0 | 0 |
| bars 창살 감옥 | 0.2 | — | 0 | 0 |
| lever 어제의 레버 | 2.13 | — | 0 | 0 |
| ambush 첫 암살 | 1.18 | 1.5 | 0 | 0 |
| backtoback 등을 맞댄 보초 | 4.14 | 3.2 | 0 | 0 |
| golem 깨어난 골렘 | 4.17 | 3.0 | 0 | 0 |
| pair 두 경비 | 5.08 | 6.0 | 0 | 0 |
| outpost 초소의 밤 | 12.06 | 14 | 0 | 0 |
| storehouse 가시 창고 | 10.11 | 13 | 0 | 0 |
| arrows 멈춘 화살 | 1.7 | 4 | 0 | 0 |
| raft 멈춘 뗏목 | 7.86 | 10 | 0 | 0 |
| blades 칼날 복도 | 6.63 | 4.5 | 0 | 0 (문 0.92초 남김) |
| heart 성채의 심장(보스) | 15.12 → **21.4** | 18 | 0 | 1 → 하트 4개 남김, 쓰러짐 0 |

> 11/12 오후(c62ee11) 보스 규칙이 "평소엔 0.35초 만에 내 쪽을 보고 따라옴, **공격 중에 바꿀 때만** 1.5초 묶임"으로 바뀌었다(Shift 연타로 15.2초에 이기던 문제). heart 풀이는 `src/dev/boss-bots.js`의 parry 봇으로 바뀌었고, 보스 세션이 잰 release_check 결과는 13/13, heart 21.4초, 전체 15.0MB(목표 한도), 첫 로딩 12.94MB. 위 표의 나머지 숫자는 1차(16:58~17:00) 측정.

점검 중 알게 된 것 (게임 코드는 안 고침):
- ~~**끝 화면이 "End of the prototype"**~~ → 11/12 밤 엔딩 화면으로 바꿈: "Out of the Keep" + 마무리 2줄 + Thanks for playing + 이번 판 기록(어제 초·별·경보) + Play again + 크레딧(제작·Fab 팩·three.js·AI 공개). 스크린샷 `devlog/shots/2026-11-12-ending/{1280x720,907x510}/after-run-en.jpg`
- **첫 방부터 차례로만 간다** — 심사자가 13방 끝의 보스까지 못 갈 수 있다. 시작 화면이나 방 고르기가 있으면 좋다(보스 세션 노트에도 같은 후보).
- **가시 창고**: 가시 11·12열이 0.45초 엇박(12열이 먼저 내려감)이라 동쪽으로 걸어서 건너면 여유가 0.05초 안팎. 10열 끝에 붙어 서서 11열이 내려가는 순간 출발 + 12열에서 구르기면 피해 0. 의도한 난이도면 그대로, 아니면 `spikePhase: i => (12 - i) * 0.45`처럼 물결 방향을 바꾸면 쉬워진다.
- 게임 안에 언어 바꾸기 버튼은 없다(브라우저 언어로만 정함). 잼에는 문제없음.
- 소리는 첫 키 입력 뒤에 켜진다(브라우저 자동재생 규칙). itch 임베드에서도 같음 — 정상.

11/12 밤 "제출 전에 더 볼 것" 점검 뒤 고친 것 (개발자님 "지금 해 줘"):
- **시작 카드**: itch 임베드는 한 번 눌러야 키가 들어오므로 첫 화면에 "Click to start"(뒤로 첫 방이 보임). 카드를 닫는 첫 입력은 행동으로 안 쓴다.
- **일시정지**: 창 밖을 누르거나 다른 탭으로 가면(윈도우 고정키 창 포함) 세상과 소리가 멈추고 "Paused · Click or press any key to continue".
- **고정키 안내**: 조작 안내를 "Shift/L"로, 카드에 "고정키 창이 뜨면 아니요, L로도 된다" 한 줄.
- **휴대폰**: 터치만 있는 기기에서는 카드에 "This game needs a keyboard".
- **모래시계 조각 5개 모두** 봇으로 수집 확인(뗏목 방 조각 포함).
- 스크린샷 `devlog/shots/2026-11-12-hold-card/`. 아직 못 한 것: 파이어폭스·사파리 시험(이 PC에 없음), 저사양 PC 속도.

스크린샷 `devlog/shots/2026-11-12-release-check/`: `first-room-en.jpg`(영어 첫 방), `after-run-en.jpg`(13방 뒤 끝 화면 "End of the prototype"),
`storehouse-1-fail-center-start.jpg`(칸 가운데서 출발 → 12열 가시에 찔림), `storehouse-2-ok-edge-roll.jpg`(끝에 붙어 출발 + 구르기 → 피해 0).

## 2. 문구

> **11/15 로그라이크 기준으로 다시 씀** (개발자님 "지금 고쳐"). 11/12 판은 "13 rooms and a boss, about 15 minutes", "Score = seconds spent in yesterday"였는데,
> 11/13 로그라이크로 바꾼 뒤 13방은 튜토리얼이 됐고 "어제에서 쓴 초"는 점수가 아니라 자원(모래)이 됐다. 아래 숫자·이름은 main `adca30d`의 코드와 `docs/roguelike/t1~t4.md`에서 확인했다:
> 유물·축복 38 + 저주 6(`src/ext/t4/items.js` id 44개), 적 13종(경비·골렘 + T2 열한 종) + 문지기 둘 + 성채지기, 정예 접두어 5, 퍼즐 장치 8종, 모래 최대 16초(1층) · 15 · 14,
> 처음 접속 메뉴에서 튜토리얼 13방 또는 바로 런을 고른다(11/15 저녁에 바꿈, `src/ext/t1-run.js` `showMenu`; 그 전엔 13방을 다 깨야 런이 열렸다). 영어 이름은 게임 안 영어 문구 그대로(Twin Wardens, Spider Queen, Archive of Memory 등).
> 한 판 길이는 아직 문구에 안 넣었다: T1 직접 플레이가 게임 시간 5분 36초(16방)·6분 52초였지만 생각하느라 멈춘 시간을 뺀 값이다. 개발자님이 한 판 해 보시면 그 시간으로 넣는다.

### 2-1. itch 프로젝트 페이지

- **Title**: `Yesterkeep`
- **Project URL**: `xmflrtm2.itch.io/yesterkeep`
- **Short description or tagline**:
  > A stealth roguelike: shift the keep between its golden past and its ruined present. The era you leave freezes.
- **Classification**: Games · **Kind**: HTML · **Release status**: In development (잼 중) · **Pricing**: No payments (무료, 잼 FAQ 권장)
- **Embed**: "This file will be played in the browser" 체크, 크기 **1280×720** + Fullscreen button 켜기 (960×540은 피하기: 층 지도 판넬이 572px라 600px 아래 화면에선 지도가 스크롤된다, 11/15 직접 플레이), Mobile friendly 끄기(키보드 게임)
- **Genre**: Action
- **Tags (10)**: `roguelike`, `stealth`, `time-travel`, `assassin`, `procedural-generation`, `top-down`, `dungeon`, `3d`, `threejs`, `github-game-off` (11/12 판의 `short`·`singleplayer`를 뺐다 — 이제 짧은 게임이 아니고, itch 태그는 10개까지)
- **AI generation disclosure**(itch 편집 페이지 체크칸): Code ✅, Text ✅(UI 문구·영어 번역), Sound ✅(효과음·음악을 코드로 합성) / Graphics ❌(Fab 에셋, 사람이 만든 것. 11/15 T5 아이콘은 코드로 그린 SVG — 아래 메모)

**Description** (페이지 본문, 영어):

```
Press Shift and the whole keep shifts between its golden past and its ruined present.
The era you leave freezes. Then the keep rearranges itself, and you go down again.

THE ERA YOU LEAVE FREEZES
Step into today and yesterday stops mid-breath. A patrolling guard hangs in place as a red ghost,
its vision cone frozen on the floor. Arrows hang in the air. A swinging blade stops mid-arc.
Walk around behind the guard in the ruins, then shift back and strike before it can turn.

A ROGUELIKE DESCENT
Start with a 13-room tutorial that teaches every rule and ends at the Warden, or skip it and start a run.
Every run goes down three floors. On each floor you choose your path on a branching map:
fights, puzzles, elites, treasure, shops and campfires. Rooms are stitched together from hand-built
pieces, each one checked to be solvable, so no two runs are alike.
Each floor ends with a gatekeeper. At the bottom, the Warden waits.
Fall, and the run is over. The memories you carry back unlock new relics and choices for the next one.

SAND: YESTERDAY COSTS TIME
Your hourglass holds about 16 seconds of yesterday. It drains while you are in the past and refills
when you take down enemies, pick up hourglass shards and clear rooms. Run dry and you are pulled back
into today, even if today there is only a pit under your feet. Decide where yesterday is worth spending.

EVERY ENEMY BENDS ONE RULE OF TIME
- Guards fall to one backstab, even after they have spotted you.
  Shift in next to them and they freeze for a moment: strike from any side.
- Stone Golems exist only today and bounce a front stab off their shields. Get behind them in yesterday, then come back.
- Time Hounds follow you through time 0.7 seconds late. Lure one over a pit that exists only in the other era.
- Shieldbearers turn at the slightest sound. Wait behind a frozen back in the other era, then shift in.
- Crossbow bolts fly only in yesterday. Leave, and they hang in midair until you return.
- Time Mages raise the fallen, but their spell only ticks while you are in yesterday.
- A Mimic is just a chest yesterday. Push the chest, and today's Mimic moves with it.
- Echoes walk your own path 2.4 seconds behind you. Wraiths are almost invisible in their own era.
- The Twin Wardens revive each other. The Spider Queen's eggs yesterday are her brood today.
- The Warden follows you through time, unless you shift in the middle of its attack. Then it loses
  track of time, stays locked in that swing, and arrives finishing the blow with its back wide open.
  If that spot is a pit in your era, it falls.
Elite prefixes (Hasty, Hardened, Time-defying, Keen-eyed, Rewinding) change how each foe has to be beaten.

PUZZLES THAT SPAN TWO ERAS
Plant a seed yesterday and a root bridge stands today. Turn a sluice wheel and the water levels swap.
Angle mirrors yesterday to bend today's moonlight onto a seal. Carry a key out of the ruins into the past.
Wind a clockwork door that only unwinds while you are in today.

38 RELICS AND BLESSINGS, 6 CURSES
Relics change how you play, not just your numbers: a wider time-shock ring, throwing daggers,
a shield that blocks the first hit in every room, moonlight that pins enemies in place.
Curses make you stronger at a price, and pay out more memories at the end of the run.

Plays in the browser (WebGL). Keyboard required. Your run is saved: close the tab and continue later.
Click the game once to start; it pauses when you click outside it.

Made for GitHub Game Off 2026 (theme: SHIFT). Source: https://github.com/xmflrtm2/yesterkeep

AI disclosure: the code was written with the AI coding assistant Claude, directed and reviewed by
the developer. The art, 3D models and animations are purchased Fab assets made by human artists.
```

**Controls** (본문 아래 또는 사이드):

| Key | Action |
|---|---|
| WASD / Arrow keys | Move |
| J / F / Left click | Stab |
| Space / K | Roll |
| Shift / L | Shift era (yesterday ↔ today). If Windows asks about Sticky Keys after a few Shift presses, choose No, or use L |
| E | Interact (levers, devices, altars, shops) |
| Q | Throw (when you carry daggers or bolts) |
| Tab / I | Your relics |
| Map: A·D / ←→, Enter | Choose the next room |
| R | Restart room |
| Esc / P | Pause |

**Credits** (본문 끝):
```
Art and animation: FANTASTIC Dungeon Pack, Modular Stylized Character (Polyart), Dagger Animation Pack,
Armored Stone Golem — from Fab, used under the Fab Standard License.
Engine: three.js (MIT).
```

**스크린샷 후보** (itch는 630×500 커버 + 스크린샷 3~5장 권장). 로그라이크 화면(지도·유물·문지기)은 지금 한국어 화면 스크린샷만 있으니 11/28에 영어로 다시 찍는다:
1. `docs/readme/banner.jpg` — 같은 방 어제|오늘 사선 (커버 630×500으로 다시 잘라야 함)
2. `docs/readme/ghost_today.jpg` + `docs/readme/backstab_yesterday.jpg` — 멈춘 경비 → 등 찌르기 (핵심 재미)
3. **층 지도**(갈림길·방 종류) — 영어로 새로 (참고: `devlog/shots/2026-11-15-t5/` T5 지도 화면)
4. **유물 고르기 창**(셋 중 하나, 저주 카드 포함이면 더 좋음) — 영어로 새로
5. **문지기**: 쌍둥이 간수(벽에 박힌 형의 등) 또는 거미 여왕 — 영어로 새로 (참고: `devlog/shots/2026-11-15-merge-r2fix/33-behind-elder.jpg`, `41-twins-down.jpg`)
6. `docs/boss/10-parry-locked.jpg` — 공격 중에 바꿔 묶인 성채지기
- 피할 것: 레버·창살만 보이는 장면(These Four Walls와 첫인상이 겹침), 한국어 화면

These Four Walls와 겹쳐 보이지 않게 쓴 점: "퍼즐 플랫포머", "분신", "몸 바꾸기", "고딕" 같은 말을 쓰지 않았고, 첫 문단부터 **세계 전체가 바뀜 + 떠난 시대가 멈춤 + 단검 잠입**을 앞세웠다. 레버는 조작표에만 있다. 로그라이크 부분도 "매번 달라지는 성채 + 적마다 시간 규칙 하나"로 다른 점을 앞세웠다.

메모: T5(11/15)의 HUD·지도 아이콘은 코드로 그린 SVG다(AI가 짠 코드가 그림). 그래서 itch 체크칸의 Graphics는 그대로 ❌로 두되, 잼 폼의 AI usage에서는 "Art / graphics"를 켤지 개발자님이 정한다(아래 2-2 표). 켜는 쪽이 더 정직하다.

### 2-2. 잼 제출 폼 (itch.io/jam/417834/add-game)

| 칸 | 넣을 것 |
|---|---|
| Project | Yesterkeep (itch 프로젝트를 먼저 만들어야 목록에 뜸) |
| GitHub repository URL | `https://github.com/xmflrtm2/yesterkeep` |
| Game description | 아래 블록 |
| Theme interpreation (한 줄) | 아래 한 줄 |
| AI usage | ✅ Code / programming · ✅ Game design / brainstorming · ✅ Testing / debugging · ✅ Writing / dialogue / narrative · ✅ Music / sound effects / voice (효과음·음악 합성 코드) · ❓ Art / graphics / animation (3D·동작은 사람이 만든 Fab, **UI 아이콘 83개는 AI가 코드로 그림** — 켜기 추천, 개발자님 결정) · ❌ I didn't use AI · ❌ Other |
| Extent of AI usage | **A lot - AI played a major role** (코드는 거의 전부 AI, 3D 그림·모델·동작은 사람이 만든 Fab, 설계 결정과 플레이 검토는 개발자) |

Game description:
```
A top-down stealth dagger roguelike where one key shifts the whole keep between its golden past and its ruined present.
The era you leave freezes: guards hang in place as red ghosts, arrows stop in midair, and you walk around behind
them before shifting back to strike. An optional 13-room tutorial teaches the rules; every run descends three floors
on a branching map, through rooms stitched from hand-built pieces. Enemies each bend one rule of time, puzzles
make yesterday's actions build today, and 29 relics, 9 blessings and 6 curses change how you play. Two gatekeepers and
the Warden wait below. Time spent in yesterday is sand, and it runs out.
Plays in the browser, keyboard required.

AI disclosure: the code was written with the AI coding assistant Claude, directed and reviewed by the developer.
The art, 3D models and animations are purchased Fab assets made by human artists.
```

Theme interpretation (한 줄):
```
SHIFT is the key you press: one tap shifts the whole keep between yesterday and today, and the era you leave freezes, so every shift is also a pause you can walk around in.
```

AI 공개 문구 (개발자님이 정한 뜻 그대로):
- 한국어: 코드는 AI 코딩 도우미 Claude로 작성하고 개발자가 지휘·검토했다. 그림·3D 모델·동작은 사람이 만든 Fab 에셋(구매)이다.
- English: The code was written with the AI coding assistant Claude, directed and reviewed by the developer. The art, 3D models and animations are purchased Fab assets made by human artists.
- (UI 아이콘을 AI 코드로 그린 것을 밝히려면 한 줄 더: "The UI icons are drawn in code written with Claude." — 위 Art 칸 결정과 같이)

## 3. 개발자님이 누를 순서

1. **itch 프로젝트 초안** — 11/12 개발자님 답: "11/27에 만들어 줘". 11/27 14:00 예약 실행(`yesterkeep-submit-prep-1127`)이 Chrome에서 `itch.io/game/new`로 **초안(Draft)**을 만들고 zip 올리기·문구·태그·커버·스크린샷·AI 체크칸까지 채운다. 공개 전환·잼 제출·약관 동의는 하지 않는다. 업로드 파일은 그날 다시 만드는 `build/itch/yesterkeep-web.zip`.
2. 초안 페이지를 열어 직접 한 판 해 보기(브라우저 임베드, 전체 화면 버튼, 소리). 튜토리얼 13방을 다 깨야 런이 열리니, 런까지 보려면 시간이 걸린다.
3. 프로젝트를 **Public**으로 바꾸고 저장. (초안은 다른 사람이 열 수 없으니 제출 전에 공개)
4. 잼 페이지 https://itch.io/jam/game-off-2026 → **Submit your project** → Project에서 Yesterkeep 고르기 → 2-2 표대로 채우기 → **Submit**.
5. 잼 제출 목록(itch.io/jam/game-off-2026/entries)에 뜨는지, 거기서 게임이 열리는지 확인.
6. 투표 기간(12/2 ~ 1/1)에는 빌드를 바꾸지 않는다. 치명적 버그만 고치고 페이지에 메모.

마감: 12/2(수) 06:37 KST. 목표: 11/29(일) 제출. GitHub 로그인·비밀번호, itch 공개 전환, 잼 Submit 버튼은 개발자님만.

## 4. 11/29까지 남은 일

### Claude 몫
| 할 일 | 언제 | 메모 |
|---|---|---|
| ~~첫 로딩 줄이기 12.9MB → 6MB~~ → 11/12 저녁 완료: 5.83MB(gltfpack 없이). 새 Fab 파일을 넣으면 `py -I tools\web_pack.py`를 다시 돌리고 release_check로 첫 로딩이 6MB 안인지 확인 | 완료 |
| ~~끝 화면 "End of the prototype" → 엔딩 문구 + 크레딧~~ | 완료 (11/12 밤) | 문구를 바꾸려면 index.html `#endCard` + lang/en.js |
| ~~시작 화면 또는 방 고르기~~ → 로그라이크로 시작 메뉴(이어하기·새 런·튜토리얼 다시 하기)는 생김. 남은 문제는 아래 줄 | — | |
| ~~처음 온 사람은 튜토리얼 13방을 다 깨야 런이 열린다~~ → 11/15 저녁 개발자님 "원하는대로 선택 가능하게": 처음 온 사람 메뉴에 **튜토리얼부터(추천) / 바로 런 시작**. 이어할 런이 있으면 이어하기 / 새 런 / 튜토리얼 하기 | 완료 | release_check가 처음 온 사람 메뉴를 확인하고 튜토리얼을 고름 |
| itch 커버 630×500, 스크린샷 4~5장, GIF | 11/28 | `tools/readme_shots.py` 장면을 늘려 영어 화면으로 |
| README에 로그라이크(층 지도·적·유물·모래) 반영 | 11/28 | 2-1 본문을 줄여서 |
| 최종 빌드 + `release_check.py` 다시 | 11/27, 11/29 | `clear-all.js`에 새 방 풀이 추가 |
| 이 파일 갱신 | 11/27 예약 실행 | 숫자·문구·남은 일 |
| (선택) 가시 창고 엇박 조정, 안 쓰는 파일 4개 빼기 | 아무 때 | 작음 |

### 개발자님 몫
| 할 일 | 언제 |
|---|---|
| ~~itch 초안을 Claude가 만들어도 되는지 답하기~~ → 11/12 "11/27에 만들어 줘" (예약 실행이 만듦) | 완료 |
| 11/27 예약이 만든 itch 초안 확인 → Public 전환 → 잼 Submit | 11/27~29 |
| 결정: 최종 제목(Yesterkeep 유지?), 코드 라이선스(All rights reserved 유지 추천), 잼 폼 AI usage의 Art 칸(UI 아이콘을 AI 코드로 그림) | 11/25 전 |
| 손으로 튜토리얼부터 런 한 판까지(특히 문지기·성채지기) + 소감. 걸린 시간을 알려 주시면 2장 문구에 한 판 길이를 넣음(지금은 길이를 안 적음 — T1 직접 플레이 게임 시간 5분 36초~6분 52초, 생각한 시간 뺀 값) | 11/27 전 |
| (선택) X·itch 게시판 홍보 문구 승인 | 제출 뒤 |
