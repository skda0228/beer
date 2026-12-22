# 맥주의 세계

> **2026-12-22 욧빠라테로 통합.** 맥주의 세계, 한일 맥주 계보도, 수입맥주 원산지는 저장소 [`yoppalatte`](https://github.com/skda0228/yoppalatte)의 `beer/`로 이동.
> 이 저장소의 `index.html`, `genealogy/beer-genealogy.html`, `origin/korea-import-beer.html`은 예전 주소를 새 페이지로 넘겨 주는 안내 파일. 옮기기 전 내용은 커밋 `8ef4f03`에 보존.
> `python3 world/build.py`를 실행하면 안내 파일이 예전 페이지로 덮이므로 실행하지 않음. 내용은 `yoppalatte`에서 수정.

첫 화면이자 중심은 **맥주의 세계**다. 라거·에일·자연발효 세 갈래와 14개 스타일, 세계 브랜드 41곳을 보여 주고,
나머지 페이지는 모두 여기서 연결된다. 오른쪽 위 **한일 맥주 비교** 버튼은 한일 맥주 계보도로 간다.

**웹 페이지 → https://skda0228.github.io/beer/**

| | |
|---|---|
| **맥주의 세계** — 사이트 첫 화면이자 중심 페이지 (라거·에일·자연발효 → 14개 스타일 → 세계 브랜드 41곳) | [`index.html`](index.html) |
| 한일 맥주 계보도 (일본 `#jp` → 한국 `#kr`) — 유일한 한일 비교 페이지, 그림 내려받기 포함 | [`genealogy/beer-genealogy.html`](genealogy/beer-genealogy.html) |
| 자세한 설명 | [`genealogy/README.md`](genealogy/README.md) |
| 수입맥주 원산지 (국내 라이선스 vs 직수입, 2026.11) | [`origin/korea-import-beer.html`](origin/korea-import-beer.html) |

## GitHub Pages 켜기 (최초 1회)

배포 워크플로(`.github/workflows/pages.yml`)는 이미 있지만, Pages 사이트 자체를 만드는 것은
`GITHUB_TOKEN` 권한 밖이라 워크플로가 대신 켜줄 수 없다
(`Create Pages site failed. Resource not accessible by integration`).
저장소 **Settings → Pages → Build and deployment → Source** 를 **GitHub Actions** 로 한 번 바꾸면
그 뒤로는 푸시할 때마다 자동 배포된다.

브랜치 배포를 쓰려면 Source를 **Deploy from a branch**, 브랜치 `claude/google-notebook-mcp-6kj8ke`,
폴더 `/ (root)` 로 지정해도 된다. 루트에 `index.html`과 `.nojekyll`이 이미 있으므로 바로 뜬다.
이 경우 위 워크플로는 지워도 된다.

한일 비교는 `genealogy/beer-genealogy.html` 한 장만 둔다. 예전의 일본·한국 단독 페이지와 단독 그림 파일은 2026.12에 지웠다.

## 맥주의 세계 고치기

내용은 [`world/data.py`](world/data.py)에만 있다. 고친 뒤 `python3 world/build.py`로 루트 `index.html`을 다시 만든다. 루트 `index.html`은 직접 고치지 않는다.
`world/index.html`과 `archive.html`은 예전 주소를 위해 첫 화면으로 넘겨 주는 안내 파일일 뿐이다. 맥주 계보 아카이브 페이지는 다른 페이지와 내용이 겹쳐 2026.12에 없앴고, 내려받기만 한일 맥주 계보도로 옮겼다.
잔 그림·왕관 배지·차트는 모두 직접 그린 SVG이며, 실제 브랜드 로고 이미지는 쓰지 않는다.

## 그 밖에

- [`NOTEBOOKLM_SETUP.md`](NOTEBOOKLM_SETUP.md) — NotebookLM MCP 설치·인증 안내
