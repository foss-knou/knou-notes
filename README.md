# knou-notes — 방송대 과목 정리 노트 · 연습 문제

FOSS KNOU 회원들이 **자기 말로** 쓴 한국방송통신대학교(KNOU) 과목 정리 노트와 연습 문제 모음입니다.
누구나 고치고 보탤 수 있는 오픈 콘텐츠이며, [CC BY-SA 4.0](LICENSE)으로 공개합니다.

> ## ⚠ 저작권 원칙 (꼭 읽어 주세요)
>
> - 노트와 문제는 **반드시 기여자 본인의 말로** 새로 써야 합니다.
> - 교재 본문, 강의 슬라이드, 기출문제를 **그대로 옮겨 적지 마세요.** (표·그림 포함)
> - 기출문제는 문제 자체가 아니라 **"어느 시험에서 다룬 개념"** 으로만 언급합니다. 퀴즈 파일의 `concept` 필드를 쓰세요.
> - 비상업적 학습 목적이며, 모든 내용은 CC BY-SA 4.0을 따릅니다.
>
> 원칙에 어긋나는 내용은 리뷰 단계에서 고치거나 되돌립니다.

## 사이트에서 보기

이 저장소의 내용은 **<https://fossknou.org/notes>** 에서 과목별·강의별 페이지로 보입니다.

- `subjects/<과목>/subject.yml` → 과목 목록과 강의 차례
- `subjects/<과목>/NN.md` → 강의 노트 페이지 (`##` 제목이 목차가 됩니다)
- `subjects/<과목>/NN.quiz.yml` → 노트 아래의 연습 문제

`main` 브랜치에 병합되면 사이트에 반영됩니다.

## 구성

```
subjects/
  unix-system/
    subject.yml      과목 정보와 강의 목록
    00.md            시작 · 출제 분석
    05.md            5강 노트
    05.quiz.yml      5강 연습 문제
    images/          노트에 쓰는 그림 (선택)
docs/FORMAT.md       파일 형식 상세 설명
scripts/validate.py  형식 검사 스크립트
```

형식은 [docs/FORMAT.md](docs/FORMAT.md)에 자세히 적어 두었습니다.

## 기여하는 방법

처음이어도 괜찮습니다. 오타 하나 고치는 것도 훌륭한 첫 기여입니다.

1. **GitHub 웹에서 바로 고치기** — 파일을 열고 연필(✏️ Edit) 버튼을 누른 뒤 고치고, "Propose changes"를 누르면 자동으로 포크와 Pull Request가 만들어집니다.
2. **포크 + PR** — 저장소를 포크하고, 브랜치를 만들어 작업한 뒤 Pull Request를 보냅니다.
3. **이슈로 요청하기** — 직접 쓰기 어렵다면 "노트 요청"이나 "오류 제보" 이슈를 남겨 주세요.

자세한 절차와 작성 요령은 [CONTRIBUTING.md](CONTRIBUTING.md)를 보세요.

로컬에서 형식을 검사하려면:

```bash
pip install pyyaml
python3 scripts/validate.py
```

PR을 보내면 GitHub Actions가 같은 검사를 자동으로 돌립니다.

## 라이선스

이 저장소의 노트·문제·문서는 [크리에이티브 커먼즈 저작자표시-동일조건변경허락 4.0 국제 라이선스(CC BY-SA 4.0)](https://creativecommons.org/licenses/by-sa/4.0/deed.ko)를 따릅니다.
가져다 쓸 때는 출처(FOSS KNOU knou-notes)를 밝히고, 고친 결과물도 같은 라이선스로 공개해 주세요.
