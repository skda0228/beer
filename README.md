# 맥주 계보 아카이브

일본 150년, 한국 90년 맥주 계보도. 연표가 아니라 **회사 혈통을 선으로 추적한 그림**이다 —
선이 모이면 합병, 갈라지면 분할.

**웹 페이지 → https://skda0228.github.io/beer/**

| | |
|---|---|
| **맥주의 세계** — 사이트 첫 페이지 (라거·에일·자연발효 → 14개 스타일 → 세계 브랜드 41곳) | [`index.html`](index.html) |
| 한일 맥주 비교 · 계보도 (일본 `#jp` → 한국 `#kr`), 첫 페이지 오른쪽 위 링크 | [`genealogy/beer-genealogy.html`](genealogy/beer-genealogy.html) |
| 자세한 설명 | [`genealogy/README.md`](genealogy/README.md) |
| 수입맥주 원산지 (국내 라이선스 vs 직수입, 2026.11) | [`origin/korea-import-beer.html`](origin/korea-import-beer.html) |
| 백주 향형 스펙트럼 (장향 → 청향, 24종) | [`baijiu/index.html`](baijiu/index.html) |
| 맥주 아카이브 (예전 첫 페이지: 계보 요약, 판도, 내려받기) | [`archive.html`](archive.html) |

## GitHub Pages 켜기 (최초 1회)

배포 워크플로(`.github/workflows/pages.yml`)는 이미 있지만, Pages 사이트 자체를 만드는 것은
`GITHUB_TOKEN` 권한 밖이라 워크플로가 대신 켜줄 수 없다
(`Create Pages site failed. Resource not accessible by integration`).
저장소 **Settings → Pages → Build and deployment → Source** 를 **GitHub Actions** 로 한 번 바꾸면
그 뒤로는 푸시할 때마다 자동 배포된다.

브랜치 배포를 쓰려면 Source를 **Deploy from a branch**, 브랜치 `claude/google-notebook-mcp-6kj8ke`,
폴더 `/ (root)` 로 지정해도 된다. 루트에 `index.html`과 `.nojekyll`이 이미 있으므로 바로 뜬다.
이 경우 위 워크플로는 지워도 된다.

예전 주소 `genealogy/jp-infographic.html`, `genealogy/kr-infographic.html`은 계보도의 `#jp`, `#kr`로
넘겨 주는 안내 페이지로 남겼다. 두 페이지가 통합본과 같은 그림을 한 벌 더 들고 있어 고칠 때마다 두 곳을 맞춰야 했기 때문이다.

## 맥주의 세계 고치기

내용은 [`world/data.py`](world/data.py)에만 있다. 고친 뒤 `python3 world/build.py`로 사이트 첫 페이지인 루트 `index.html`을 다시 만든다. 루트 `index.html`은 직접 고치지 않는다.
잔 그림·왕관 배지·차트는 모두 직접 그린 SVG이며, 실제 브랜드 로고 이미지는 쓰지 않는다.

## 그 밖에

- [`NOTEBOOKLM_SETUP.md`](NOTEBOOKLM_SETUP.md) — NotebookLM MCP 설치·인증 안내
