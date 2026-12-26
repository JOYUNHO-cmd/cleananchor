# 클린앵커 홈페이지

종합청소업체 클린앵커의 홈페이지입니다.
주소: https://joyunho-cmd.github.io/cleananchor/

`main` 가지에 올리면 GitHub Pages가 1~2분 안에 위 주소에 반영합니다.

## 쪽 구성

| 쪽 | 파일 |
| --- | --- |
| 홈 | `index.html` |
| 회사 소개 | `about.html` |
| 서비스 7가지 | `service-wall` 외벽 · `service-window` 유리창 · `service-carpet` 카페트·인조잔디 · `service-completion` 준공 · `service-commercial` 상업시설 · `service-odor` 냄새 · `service-special` 특수 |
| 현장 사례 52곳 | `cases.html`(목록), `cases/` 폴더(현장마다 한 쪽) |
| 견적 문의 | `contact.html` |
| 없는 주소로 왔을 때 | `404.html` |

위 `.html` 파일은 모두 자동으로 만들어집니다. **직접 고치면 다음에 만들 때 지워지므로** 아래 내용 파일을 고칩니다.

## 내용 고치기

| 바꿀 것 | 고칠 파일 |
| --- | --- |
| 전화번호, 이메일, 주소, 카카오톡·유튜브 주소 | `tools/content_site.py` 맨 위 `SITE` |
| 서비스 설명, 자주 묻는 질문, 진행 순서, 작업 지역 | `tools/content_site.py` |
| 현장 사례(글, 사진 설명, 순서) | `tools/content_cases.py` |
| 쪽의 짜임새와 버튼 | `tools/build.py` |
| 색, 글자 크기, 배치 | `assets/css/site.css` (맨 위에 색 이름이 모여 있습니다) |
| 움직임, 견적 신청서 동작 | `assets/js/site.js` |

고친 뒤 이 폴더에서 아래를 실행하면 64쪽을 새로 만들고, 빠진 파일과 끊긴 링크를 검사합니다. Python 말고 따로 설치할 것은 없습니다.

```powershell
python tools/build.py
```

## 글 쓰는 법

손님 가운데 어르신이 많으므로 쉬운 우리말로 씁니다.

- 영어를 옮긴 듯한 말은 우리말로 풀어 씁니다. `안 지워집니다` → `지워지지 않습니다`, `사진이나 방문으로 확인합니다` → `사진을 보거나 직접 찾아가 살핍니다`, `지나는 분을 위한 표시` → `지나는 분이 다치지 않게 표시`
- `~까지.`처럼 토막 난 말로 끝내지 않고 `~까지 닦습니다.`로 끝맺습니다.
- `안 되는`, `높은 곳`처럼 한 글자 낱말이 줄 끝에 홀로 남지 않게 묶는 일은 `tools/build.py`가 알아서 합니다.

## 현장 사례 하나 더 넣기

1. 사진을 두 크기의 webp로 저장합니다. 예: `assets/img/case/w20-1.webp`(긴 쪽 1400), `assets/img/case/w20-1-s.webp`(긴 쪽 760)
2. `tools/content_cases.py`에 다른 현장 한 덩어리를 복사해 붙이고 이름, 지역, 글, 사진 번호를 바꿉니다. 단계는 `전`, `중`, `후`입니다.
3. `python tools/build.py`를 실행합니다. 사례 목록, 서비스 쪽, 현장 수가 함께 바뀝니다.

사진을 올리기 전에 **얼굴, 차 번호판, 다른 가게 전화번호**가 보이는지 확인하고 가립니다. 화재·유품정리처럼 조심스러운 현장은 지역을 시·구까지만 적습니다.

## 사진과 영상

| 폴더 | 내용 |
| --- | --- |
| `assets/img/case` | 현장 사진 301장 |
| `assets/img/compare` | 손잡이로 밀어 보는 전·후 사진 12쌍 (`-a` 전, `-b` 후) |
| `assets/video/clip` | 움직이는 사진 33개. GIF보다 선명하고 가벼운 소리 없는 mp4이며, 화면에 보일 때만 재생합니다 |
| `assets/video/film` | 눌러서 보는 영상 11개. 이 가운데 `window`, `paju`, `yeouido`, `seongnam`, `gym` 다섯 개는 끝에 상담 전화번호가 나오므로, 번호가 바뀌면 영상도 바꿔야 합니다 |
| `assets/img/brand` | 로고, 앱 아이콘, 주소를 보낼 때 뜨는 그림 `og.jpg`. 이 그림은 `tools/og.html`을 가로 1200, 세로 630 크기로 찍어 만듭니다 |
| `assets/img/site` | 홈 첫 화면 사진(`hero-wide` 넓은 화면, `hero-phone` 휴대폰), 대표 사진, 차량 사진 |

홈 첫 화면은 사진 속 파란 유리창 위에 흰 글씨를, 그 아래 흰 벽 위에 단추를 놓았습니다. 사진을 바꿀 때는 글씨가 놓일 곳이 어두운 사진을 고르고, `assets/css/site.css`의 `첫 화면` 부분에서 유리창이 끝나는 높이(63.7%)를 새 사진에 맞게 고칩니다.

## 견적 신청서

서버가 없으므로 신청서를 저장하거나 대신 보내지 않습니다. 고른 내용을 글로 만들어 문자, 카카오톡, 이메일로 손님이 직접 보내게 합니다.

## 예전 파일

`assets/hero.jpg`, `glass.jpg`, `commercial.jpg`, `restoration.jpg`와 `brand/` 폴더는 예전 홈페이지에서 쓰던 것으로, 지금은 쓰지 않습니다.
예전 홈페이지는 `git show d42c290:index.html`로 다시 볼 수 있습니다.
