# 블로그 구조 및 글 작성 가이드

## 1. 폴더 구조

```text
.
├── notes/              # 작성하는 모든 글과 카테고리 목차
│   ├── chemistry/      # /notes/chemistry/...
│   ├── machine_learning/ # /notes/machine_learning/...
│   ├── tools/          # /notes/tools/...
│   └── 404.md          # /404.html
├── lab/                # Python 미니 실험 코드 (GitHub 버전 관리 O, 웹 빌드 제외)
│   ├── plot_style.py   # 블로그 테마 색상 및 그래프 저장 공통 유틸
│   └── chemistry/      # notes/ 하위 구조와 1:1 대응 (예: lab/chemistry/<파일명>/run.py)
├── assets/
│   ├── img/            # 본문 및 실험 그래프 이미지 (예: assets/img/chemistry/<파일명>/)
│   └── icons/          # 브라우저 탭 아이콘 및 사이드바 로고
├── index.md            # 메인 홈 및 소개(About) 화면 (/)
└── _config.yml         # 블로그 제목, 소개글(author), 사이드바 메뉴 설정
```

---

## 2. 새 글 작성하기

1. **파일 생성**: `notes/<주제_폴더>/<파일명>.md`
   - 머릿말(Front Matter): `layout: page`와 `hide_description: false`는 기본값으로 자동 적용됩니다.
     ```yaml
     ---
     title: 제목
     description: >
       한 줄 요약 설명
     ---
     ```
   - 본문: 일반 Markdown 문법으로 작성 (수식은 `$$...$$`, 이미지는 `/assets/img/파일명.png` 경로 사용)

2. **목록에 링크 추가**: `notes/<주제_폴더>/index.md`
   ```markdown
   ## 섹션 제목
   * [표시할 제목]{:.heading.flip-title} --- 간단한 설명
   {:.related-posts.faded}

   [표시할 제목]: 파일명
   ```

---

## 3. 새 주제(카테고리) 폴더 추가하기

1. `notes/<새_주제>/index.md` 파일 생성 (별도 `permalink` 지정 불필요, 자동으로 `/notes/<새_주제>/` 주소가 됩니다)
2. `_config.yml`의 `menu:` 항목에 사이드바 링크(`url: /notes/<새_주제>/`) 추가

---

## 4. 실험 코드 작성 및 그래프 내보내기 (`lab/`)

`notes/<주제>/<노트명>.md`에 들어갈 실험은 `lab/<주제>/<노트명>/run.py`에 작성합니다.

```python
import matplotlib.pyplot as plt
from lab.plot_style import apply_style, save_fig

apply_style()
fig, ax = plt.subplots(figsize=(6, 4))
# ... 플롯 작성 ...
save_fig(fig, "chemistry", "<노트명>", "fig1.svg")
```
- 실행: `uv run --directory lab python chemistry/<노트명>/run.py`
- 새 패키지 추가: `uv add --directory lab <패키지명>`
- 마크다운 첨부: `![설명](/assets/img/chemistry/<노트명>/fig1.svg)`

---

## 5. 로컬 미리보기 실행하기

```bash
bundle exec jekyll serve --host localhost
```
- 브라우저에서 http://localhost:4000 접속 (파일을 수정·저장한 뒤 브라우저를 새로고침하면 반영됩니다. 단, `_config.yml` 수정 시에는 서버 재시작 필요)
