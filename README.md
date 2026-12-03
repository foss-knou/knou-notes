# knou-notes — 방송대 과목 정리 노트 · 연습 문제

방송대(한국방송통신대학교) 강의 요약노트와 복습용 연습문제, FOSS KNOU 회원들이 함께 만들어가는 요약노트입니다.
누구나 고치고 보탤 수 있는 오픈 콘텐츠이며, [CC BY-SA 4.0](LICENSE)으로 공개합니다.

> ## ⚠ 저작권 원칙 (꼭 읽어 주세요)
>
> - 노트와 문제는 **반드시 직접 정리해서** 새로 작성해야 합니다.
> - 교재 본문, 강의 슬라이드를 **그대로 옮겨 적지 마세요.** (표·그림 포함)
> - **기출문제는 옮기지도, 참고하지도, 언급하지도 않습니다.** 기출문제의 저작권은 학교에 있고, 학사운영과가 기출을 활용한 문제풀이 서비스는 허용하지 않는다고 답했습니다(2026년 12월).
> - 연습문제는 강의 내용을 바탕으로 새로 만든 **복습 문제**이며 학교 시험·문제은행과 관계없습니다.
> - 비상업적 학습 목적이며, 모든 내용은 CC BY-SA 4.0을 따릅니다.
>
> 원칙에 어긋나는 내용은 리뷰 단계에서 고치거나 되돌립니다.

## 사이트에서 보기

이 저장소의 내용은 **<https://fossknou.org/notes>** 에서 과목별·강의별 페이지로 보입니다.

- `subjects/<과목>/subject.yml` → 과목 목록과 강의 차례
- `subjects/<과목>/NN.md` → 강의 노트 페이지 (`##` 제목이 목차가 됩니다)
- `subjects/<과목>/NN.quiz.yml` → 노트 아래의 연습 문제

`main` 브랜치에 병합되면 사이트에 반영됩니다.

## 다루는 과목

컴퓨터과학과 **전공 과목만** 다룹니다(교양·일반선택 제외). 2026학년도 교육과정 기준 30과목이며, 강의 차례는 학과 홈페이지의 과목별 강의 정보를 따릅니다.

| 학년·학기 | 과목 |
|-----------|------|
| 1학년 1학기 | [파이썬프로그래밍기초](subjects/python-basics/subject.yml) · [유비쿼터스컴퓨팅개론](subjects/ubiquitous-computing/subject.yml) |
| 1학년 2학기 | [AI리터러시](subjects/ai-literacy/subject.yml) · [컴퓨터과학개론](subjects/intro-cs/subject.yml) · [C프로그래밍](subjects/c-programming/subject.yml) |
| 2학년 1학기 | [이산수학](subjects/discrete-math/subject.yml) · [HTML5웹프로그래밍](subjects/html5-web/subject.yml) · [Java프로그래밍](subjects/java-programming/subject.yml) |
| 2학년 2학기 | [오픈소스기반데이터분석](subjects/open-source-data-analysis/subject.yml) · [프로그래밍언어론](subjects/programming-languages/subject.yml) · [선형대수](subjects/linear-algebra/subject.yml) · [자료구조](subjects/data-structures/subject.yml) |
| 3학년 1학기 | [인공지능](subjects/artificial-intelligence/subject.yml) · [데이터베이스시스템](subjects/database-systems/subject.yml) · [디지털논리회로](subjects/digital-logic/subject.yml) · [운영체제](subjects/operating-systems/subject.yml) · [알고리즘](subjects/algorithms/subject.yml) |
| 3학년 2학기 | [컴퓨터구조](subjects/computer-architecture/subject.yml) · [UNIX시스템](subjects/unix-system/subject.yml) · [시뮬레이션](subjects/simulation/subject.yml) · [머신러닝](subjects/machine-learning/subject.yml) · [JSP프로그래밍](subjects/jsp-programming/subject.yml) |
| 4학년 1학기 | [소프트웨어공학](subjects/software-engineering/subject.yml) · [컴퓨터보안](subjects/computer-security/subject.yml) · [정보통신망](subjects/data-communications/subject.yml) · [컴퓨터그래픽스](subjects/computer-graphics/subject.yml) · [모바일앱프로그래밍](subjects/mobile-app/subject.yml) |
| 4학년 2학기 | [컴파일러구성](subjects/compiler/subject.yml) · [클라우드컴퓨팅](subjects/cloud-computing/subject.yml) · [딥러닝](subjects/deep-learning/subject.yml) |

교육과정이 바뀌어 새 과목이 생기면 `subjects/`에 추가합니다.

### 없어진 과목은 지우지 않고 아카이브로

교육과정에서 빠진 과목은 **지우지 말고 `archive/` 폴더로 옮깁니다.** 형식은 그대로이고, 사이트에서는 목록 맨 아래 **아카이브** 묶음에 보입니다. 노트·연습문제·회원들의 오답노트도 그대로 남습니다.

```bash
git mv subjects/<과목> archive/<과목>
```

다시 개설되면 `subjects/`로 되돌리면 됩니다. 실수로 과목 폴더를 지워도 사이트는 지우지 않고 마지막 내용을 아카이브로 보관합니다(이때는 GitHub에 파일이 없으니 더 고칠 수 없습니다).

## 구성

```
subjects/
  intro-cs/
    subject.yml      과목 정보와 강의 목록
    00.md            시작 · 공부 안내 (선택)
    01.md            1강 노트
    01.quiz.yml      1강 연습 문제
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
