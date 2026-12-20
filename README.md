# 우간다 한인교회 홈페이지 (ukc)

우간다 캄팔라에 있는 우간다 한인교회(Uganda Korean Church) 홈페이지입니다.
네이버 블로그 [blog.naver.com/ugandakc](https://blog.naver.com/ugandakc)의 글 99편과 사진 571장을 옮겨 와 만들었습니다.

## 구성
| 파일 | 내용 |
|---|---|
| `index.html` | 홈: 표어, 예배 시간, 담임목사 인사, 선교 사역, 최근 소식 |
| `about.html` | 인사말, 교회 표어, 연혁(2000–2012), 시설, 지난 사진, 부서와 모임 |
| `worship.html` | 예배·모임 시간, 연간 일정, 절기 예배 기록 |
| `mission.html` | 의료 선교, 물 사역, 섬 선교, 이웃 나눔 |
| `news.html` | 교회 소식 전체 (연도별 보기) |
| `life.html` | 우간다 생활·단기선교·자녀 교육·여행 정보 |
| `visit.html` | 주소, 연락처, 약도 |
| `posts/*.html` | 블로그 글 99편, 사진은 원래 순서대로 |

## 수정하는 법
- 글 내용: `content/posts.json`
- 교회 정보·예배 시간·연혁·연간 일정: `tools/build.py` 위쪽의 `CHURCH`, `WORSHIP`, `HISTORY`, `ANNUAL`
- 디자인: `assets/css/style.css`
- 사진: `assets/photos/` (웹용으로 줄인 사본, 가로 최대 1600px)

고친 뒤 다시 만들기:
```
python3 tools/build.py
```

## 배포
정적 파일만 있어 GitHub Pages에서 바로 열립니다. Settings → Pages → Branch `main` / `/ (root)`.

## 확인이 필요한 내용
블로그 글은 2013–2018년에 쓰였습니다. 예배 시간, 전화번호, 담임목사, 생활정보(비자·환전·예방접종)는 현재와 다를 수 있으니 확인 후 고쳐 주세요.
