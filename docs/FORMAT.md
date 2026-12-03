# 콘텐츠 형식

이 문서는 저장소 파일 형식을 정리한 것입니다. 사이트 모듈과 `scripts/validate.py`가 이 규칙을 따릅니다.

## 디렉터리 구조

```
subjects/<slug>/subject.yml      과목 정보 (필수)
subjects/<slug>/00.md            시작 · 출제 분석 페이지 (선택)
subjects/<slug>/NN.md            NN강 노트 (선택, NN = 01..99 두 자리)
subjects/<slug>/NN.quiz.yml      NN강 연습 문제 (선택)
subjects/<slug>/images/...       그림 (png, jpg, webp, svg)
archive/<slug>/...               교육과정에서 빠진 과목 (subjects/ 와 같은 형식)
```

- 교육과정에서 빠진 과목은 지우지 않고 `archive/` 로 옮깁니다(`git mv subjects/<slug> archive/<slug>`). 사이트에서는 "아카이브" 묶음에 보입니다.
- 같은 `slug` 가 `subjects/` 와 `archive/` 에 동시에 있으면 오류입니다. 문제 키(`<slug>/<NN>/<id>`)는 폴더와 상관없이 같으므로 옮겨도 회원 기록이 이어집니다.

- `slug`는 영문 소문자·숫자·하이픈 2~40자: `[a-z0-9-]{2,40}` (예: `unix-system`)
- `NN`은 반드시 두 자리입니다. `5.md`가 아니라 `05.md`.
- `NN.md`, `NN.quiz.yml`의 강의 번호는 `subject.yml`의 `lectures`에 있어야 합니다.

## subject.yml

```yaml
title: UNIX시스템                 # 필수
department: 컴퓨터과학과           # 선택
grade: 2                           # 선택, 정수 (학년)
semester: 2                        # 선택, 1 또는 2 (개설 학기)
evaluation_basis: 2026학년도 2학기  # 선택, 평가 방법이 어느 학기 안내 기준인지
info_url: https://cs.knou.ac.kr/...  # 선택, 학과 강의정보 주소 (https://…knou.ac.kr/ 만)
evaluation:                        # 선택, 학과 강의정보의 "평가방법 및 출제범위" 표를 그대로 옮김
  - type: 기말시험                  # 필수, 평가 유형
    method: 온라인출석시험(객관식)    # 선택, 평가 방법
    range: 교재 전체                 # 선택, 출제 범위
    note: 시험일정 추후공지           # 선택, 비고
description: 한 줄 소개             # 선택
order: 10                          # 선택, 정수 (과목 정렬 순서)
lectures:                          # 필수, 목록
  - no: 1                          # 정수 1..99, 중복 없이 오름차순
    title: 리눅스 소개              # 필수
  - no: 2
    title: 리눅스 설치
```

## 강의 노트 (NN.md)

맨 앞에 `---`로 감싼 YAML 머리말을 둘 수 있습니다(선택).

```markdown
---
title: 리눅스 시작과 종료     # 선택, subject.yml의 강의 제목 대신 사용
summary: 부팅 순서, 타깃, 종료 명령 정리   # 선택, 한 줄
updated: 2026-12-03          # 선택, YYYY-MM-DD
---

## 부팅 순서

본문은 Markdown입니다.
```

- 본문은 Markdown Extra 문법을 씁니다: 표, 펜스 코드 블록(```` ``` ````), 각주(`[^1]`), 정의 목록.
- `## ` 제목이 구역의 시작이며, 사이트의 페이지 목차가 됩니다.
- 그림은 상대 경로 `images/...`만 씁니다: `![부팅 순서](images/boot.png)`. 외부 URL이나 `../` 경로는 안 됩니다.
- 그림 파일·폴더 이름은 영문·숫자와 `_` `.` `-`만 씁니다(`[A-Za-z0-9_-][A-Za-z0-9_.-]*`, `..` 금지). 한글·공백이 든 이름은 사이트에서 빠집니다. `images/` 아래 5단계(파일 이름 포함)까지만 둘 수 있고, 경로 뒤에 `?...`나 `#...`를 붙이지 않습니다.

### 강조 상자 (callout)

```markdown
::: trap 함정
`init 6`은 종료가 아니라 재부팅이다.
:::
```

| 종류 | 기본 이름 | 쓰임 |
|------|-----------|------|
| `trap` | 함정 | 헷갈리기 쉬운 부분 |
| `emphasis` | 강의 강조 | 강의에서 강조한 내용 |
| `tip` | 팁 | 외우는 요령, 실습 팁 |
| `key` | 핵심 | 꼭 알아야 할 정리 |
| `warn` | 주의 | 실수하면 위험한 것 |

- 여는 줄은 `::: 종류` 또는 `::: 종류 이름`입니다. 이름을 쓰면 기본 이름 대신 보입니다.
- 닫는 줄은 `:::` 한 줄입니다.
- 상자 안에서도 Markdown(목록, 코드 등)을 쓸 수 있습니다.
- 상자 안에 상자를 넣을 수 없습니다.

## 연습 문제 (NN.quiz.yml)

```yaml
questions:
  - id: q001                    # 필수, [a-z0-9-]{1,40}, 같은 강의 안에서 중복 금지
    question: |                 # 필수, Markdown
      systemd에서 재부팅에 해당하는 타깃은?
    choices:                    # 필수, 2~5개, 짧은 Markdown
      - "`poweroff.target`"
      - "`rescue.target`"
      - "`reboot.target`"
      - "`graphical.target`"
    answer: 3                   # 필수, 1부터 세는 보기 번호
    explanation: |              # 필수, Markdown
      런레벨 6에 해당하는 것이 `reboot.target`이다.
    concept: 자주 나오는 개념     # 선택, 기출에서 다룬 개념 표시 (원문 금지)
    difficulty: 1               # 선택, 1..3
```

- 문제의 전체 키는 `<slug>/<NN>/<id>`입니다(예: `unix-system/05/q001`). 사이트가 풀이 기록을 이 키로 저장하므로 **기존 id는 절대 바꾸거나 다시 쓰지 않습니다.**
- 보기에 `:` 나 `` ` `` 같은 문자가 있으면 따옴표로 감싸세요.

## 파일 공통

- 모든 파일은 UTF-8로 저장합니다. 맨 앞의 BOM은 무시합니다.
- YAML(`subject.yml`, `NN.quiz.yml`, 머리말)은 위 예시처럼 들여쓴 `키: 값`과 `- ` 목록, 문자열(`|`, `>` 포함)만 씁니다. 사이트는 작은 YAML 읽개를 쓰므로 다음은 **쓸 수 없습니다** (`scripts/validate.py`가 오류로 알려 줍니다):
  - 한 줄 매핑 `{no: 1, title: ...}` — 여러 줄로 풀어 씁니다
  - 앵커 `&이름`, 별칭 `*이름`, 태그 `!...`/`!!str` — 이 기호로 시작하는 값은 따옴표로 감쌉니다
  - 복합 키 `? ...`
  - 여러 줄에 걸치거나 중첩된 한 줄 목록 `[...]` (`[a, b]`처럼 한 줄에서 닫는 목록은 됩니다)

## 저작권 원칙

노트와 문제는 직접 정리해서 새로 작성합니다. 교재 본문·강의 슬라이드·기출문제를 그대로 옮기지 않으며, 기출은 `concept` 필드로 "어느 시험에서 다룬 개념"으로만 언급합니다. 비상업적 학습 목적이며 CC BY-SA 4.0을 따릅니다.

## 검사

```bash
pip install pyyaml
python3 scripts/validate.py
```

문제가 있으면 `파일:줄: 문제` 형식으로 출력하고 종료 코드 1을 돌려줍니다.
