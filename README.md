# 클린앵커(Clean Anchor) 홈페이지 패키지 안내서

이 압축 파일에는 클린앵커 개편 홈페이지의 독립 실행 HTML 파일, 개별 SVG 브랜드 로고·파비콘, 그리고 추후 실제 현장 사진·영상으로 쉽게 교체할 수 있는 이미지 에셋 폴더가 들어 있습니다.

## 1. 폴더 및 파일 구성

```text
cleananchor/
├── index.html                   # 이미지·CSS·JS·SVG 로고가 모두 내장된 독립 단일 파일 (바로 실행 가능)
├── brand/
│   ├── logo_cleananchor_dark.svg   # 밝은 배경/스크롤 헤더/문서용 다크 네이비 로고
│   ├── logo_cleananchor_white.svg  # 어두운 배경/히어로 오버레이/푸터용 화이트 로고
│   └── favicon.svg                 # 브라우저 탭 파비콘용 앵커 심볼
├── assets/                      # 현재 사용 중인 시각 참고용 이미지 원본 (권장 비율 기준)
│   ├── hero.jpg                    # 히어로 배경 (권장 16:9 / 1920x1080px)
│   ├── glass.jpg                   # 유리창·외벽 대표컷 (권장 16:10 또는 4:3 / 1200x750px)
│   ├── commercial.jpg              # 상업시설·영상 썸네일 슬롯 (권장 16:9 / 1280x720px)
│   └── restoration.jpg             # 화재·침수·장비 대표컷 (권장 4:3 / 1200x900px)
└── README.md                    # 본 안내서
```

## 2. 바로 열어보는 방법

- `index.html` 파일을 더블클릭해 **Chrome, Edge, Safari** 등 웹 브라우저에서 바로 여시면 됩니다.
- 별도 서버나 설치 과정 없이 6개 화면(홈 / 회사소개 / 서비스·체크리스트 / 청소현장 사례 / 이용안내·FAQ / 견적문의·위치), 필터·검색, 상담 요약기, Google 지도 링크가 모두 동작합니다.

## 3. 실제 현장 사진·영상으로 교체하는 방법

### A. 사진 교체 (`ASSET_IMAGES` 객체)
`index.html` 파일을 메모장이나 코드 에디터(VS Code 등)로 열고 **`ASSET_IMAGES`** 를 검색하세요.

```js
var ASSET_IMAGES = {
  hero: './assets/hero.jpg',            // 히어로 배너 배경 (16:9, 1920x1080 권장)
  glass: './assets/glass.jpg',          // 유리창·외벽 서비스 대표컷 (16:10 또는 4:3)
  commercial: './assets/commercial.jpg',// 상업시설·영상 썸네일 (16:9)
  restoration: './assets/restoration.jpg'// 화재·침수·장비 대표컷 (4:3)
};
```

- 준비하신 실제 현장 사진을 `assets/` 폴더에 같은 파일명으로 덮어쓰거나, 업로드된 이미지 URL(또는 `./assets/파일명.jpg`)로 위 값을 바꿔 주시면 됩니다.
- 모든 미디어 슬롯은 `aspect-ratio`와 `object-cover`가 적용되어 있어 해상도가 달라도 비율이 깨지지 않습니다.

### B. 현장 영상 / YouTube 링크 교체
- 홈 화면의 **FIELD VIDEO & SHORTS** 섹션(`16:9 VIDEO SLOT`) 내부 `<img>` 영역을 `<iframe src="https://www.youtube.com/embed/영상ID" class="w-full h-full" allowfullscreen></iframe>` 또는 `<video src="./assets/field.mp4" controls class="w-full h-full object-cover"></video>`로 교체하시면 됩니다.
- 유튜브 채널 주소 변경이 필요하면 HTML 내에서 `https://m.youtube.com/@cleananchor/shorts` 를 검색해 수정하세요.

## 4. 실제 도메인(`cleananchor.com`) 배포 전 권장 사항

- 현재 상담 폼은 개인정보를 외부 서버로 자동 전송하지 않는 **요청 내용 미리보기(복사·문자·이메일·카카오톡 연동)** 방식입니다. 실서비스 운영 시 자동 알림톡/이메일 접수 서버(웹훅 등)를 연결하면 전환율이 더욱 높아집니다.
- `assets/` 폴더의 실제 파일 경로로 연결해 배포할 때는 `index.html`을 `assets/`, `brand/` 폴더와 함께 호스팅 루트에 업로드하시면 됩니다.
