#!/usr/bin/env python3
"""knou-notes 형식 검사기.

docs/FORMAT.md 의 규칙을 검사한다. 표준 라이브러리 + PyYAML 만 사용한다.
문제가 있으면 "파일:줄: 문제" 형식으로 출력하고 종료 코드 1 을 돌려준다.

사용법: python3 scripts/validate.py [저장소 경로]
"""
import os
import re
import sys
import datetime

try:
    import yaml
except ImportError:
    print("PyYAML 이 필요합니다: pip install pyyaml", file=sys.stderr)
    sys.exit(2)

SLUG_RE = re.compile(r"^[a-z0-9-]{2,40}$")
NOTE_RE = re.compile(r"^(\d{2})\.md$")
QUIZ_RE = re.compile(r"^(\d{2})\.quiz\.yml$")
QID_RE = re.compile(r"^[a-z0-9-]{1,40}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
CALLOUT_RE = re.compile(r"^:::(.*)$")
MD_IMG_RE = re.compile(r"!\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+[\"'][^)]*)?\)")
HTML_IMG_RE = re.compile(r"<img\b[^>]*\bsrc\s*=\s*[\"']([^\"']+)[\"']", re.I)
REF_DEF_RE = re.compile(r"^\s{0,3}\[[^\]^]+\]:\s*(\S+)")
# 사이트 모듈(FossnoteSync::rewriteImages)이 받는 그림 경로 조각과 같게 맞춘다
IMG_SEG_RE = re.compile(r"^[A-Za-z0-9_-][A-Za-z0-9_.-]*$")
IMG_MAX_DEPTH = 5   # images/ 아래 경로 조각 수(파일 이름 포함) 최대값

CALLOUT_TYPES = {"trap", "emphasis", "tip", "key", "warn"}
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".svg"}
SUBJECT_KEYS = {"title", "department", "grade", "semester", "exam",
                "evaluation", "evaluation_basis", "info_url",
                "description", "order", "lectures"}
EVALUATION_KEYS = {"type", "method", "range", "note"}
INFO_URL_RE = re.compile(r'^https://([a-z0-9-]+\.)*knou\.ac\.kr/[^\s"<>]*$', re.I)
LECTURE_KEYS = {"no", "title"}
FRONT_KEYS = {"title", "summary", "updated"}
QUESTION_KEYS = {"id", "question", "choices", "answer", "explanation",
                 "concept", "difficulty"}

errors = []


# 사이트는 Markdown 의 HTML 을 걸러 낸다. 표준 HTML 태그가 아닌 <...> (예: <class 'int'>, <stdio.h>)는
# 태그로 읽혀 통째로 사라지므로, 코드(백틱) 밖에 있으면 오류로 알린다.
HTML_TAGS = set("""a abbr b bdi bdo blockquote br caption cite code col colgroup dd del details dfn div dl dt em
figcaption figure h1 h2 h3 h4 h5 h6 hr i img ins kbd li mark ol p pre q rp rt ruby s samp small span strong sub
summary sup table tbody td tfoot th thead time tr u ul var wbr""".split())
RAW_TAG_RE = re.compile(r"<(/?)([A-Za-z][^\s/>]*)([^>]*)>?")
INLINE_CODE_RE = re.compile(r"(`+)(?:(?!\1).)+?\1")


def raw_tag(text):
    """코드 밖에서 HTML 로 읽혀 사라질 <...> 를 찾아 돌려준다. 없으면 None."""
    fence = None
    for line in str(text).splitlines():
        fm = re.match(r"^\s{0,3}(`{3,}|~{3,})", line)
        if fence is not None:
            if fm and fm.group(1)[0] == fence[0] and len(fm.group(1)) >= len(fence):
                fence = None
            continue
        if fm:
            fence = fm.group(1)
            continue
        plain = INLINE_CODE_RE.sub("", line)
        for m in RAW_TAG_RE.finditer(plain):
            name = m.group(2)
            if re.match(r"(?i)(https?|ftp|mailto):", name) or "@" in name:
                continue  # 자동 링크 <https://…>, <a@b.c>
            if name.lower() in HTML_TAGS:
                continue
            return m.group(0)
    return None


def check_raw_tag(path, line, text, what):
    t = raw_tag(text)
    if t:
        err(path, line, "%s의 '%s' 는 HTML 태그로 읽혀 화면에서 사라집니다. 백틱(`)으로 감싸 코드로 쓰세요 (예: `%s`)" % (what, t, t))


def err(path, line, msg):
    errors.append((path, line, msg))


def is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def is_text(v):
    return isinstance(v, str) and v.strip() != ""


def opt_str(loader, node):
    """사이트 모듈 optString 과 같게: 없음/null 은 '', 숫자는 문자열로, 공백은 하나로. 문자열이 아니면 None."""
    v = value(loader, node)
    if v is None:
        return ""
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        v = str(v)
    if not isinstance(v, str):
        return None
    return re.sub(r"\s+", " ", v).strip()


# 사이트 모듈이 자르는 길이(넘치면 사이트에서 잘리므로 여기서 오류로 막는다)
STR_LIMITS = {"department": 60, "exam": 100, "description": 300,
              "evaluation_basis": 100, "info_url": 300}
# concept 에 시험·기출과 잇는 말을 막는다 (학교가 기출 활용 문제풀이를 허용하지 않음, 2026-12)
EXAM_WORDS = re.compile(r"기출|빈출|족보|출제|시험|기말|중간고사|단골|(자주|많이|매년|잘)\s*나[오온와]|문제\s*은행|학년도|(?<!\d)(19|20)?\d\d\s*년")
EVAL_LIMIT = 200


def read_text(path):
    """UTF-8 파일을 읽는다(BOM 은 떼어 냄). 실패하면 None."""
    try:
        with open(path, encoding="utf-8-sig", newline="") as f:
            text = f.read()
    except UnicodeDecodeError:
        err(path, 1, "UTF-8 로 저장되지 않았습니다")
        return None
    return text.replace("\r\n", "\n").replace("\r", "\n")


# ---------------------------------------------------------------- YAML 도우미

def check_yaml_subset(path, text, line_offset=0):
    """사이트의 YAML 읽개(FossnoteYaml)가 지원하지 않는 문법을 찾아 오류로 보고한다.

    PyYAML 은 받아들이지만 사이트에서는 과목 전체가 반영되지 않는 형식들:
    앵커(&), 별칭(*), 태그(!), 한 줄 매핑({...}), 복합 키(?),
    여러 줄에 걸치거나 중첩된 한 줄 목록([...]).
    """
    flow_seq = []   # 열린 한 줄 목록의 시작 줄
    try:
        for tok in yaml.scan(text, Loader=yaml.SafeLoader):
            ln = line_offset + tok.start_mark.line + 1
            if isinstance(tok, (yaml.AnchorToken, yaml.AliasToken, yaml.TagToken)):
                err(path, ln, "앵커(&), 별칭(*), 태그(!)는 쓸 수 없습니다. 값을 따옴표로 감싸 주세요")
            elif isinstance(tok, yaml.FlowMappingStartToken):
                err(path, ln, "한 줄 매핑({...})은 쓸 수 없습니다. 여러 줄로 풀어 써 주세요")
            elif isinstance(tok, yaml.KeyToken):
                if text[tok.start_mark.index:tok.start_mark.index + 1] == "?":
                    err(path, ln, "복합 키(?)는 쓸 수 없습니다")
            elif isinstance(tok, yaml.FlowSequenceStartToken):
                if flow_seq:
                    err(path, ln, "한 줄 목록([...]) 안에 목록을 넣을 수 없습니다")
                flow_seq.append(ln)
            elif isinstance(tok, yaml.FlowSequenceEndToken) and flow_seq:
                start = flow_seq.pop()
                if start != ln:
                    err(path, start, "한 줄 목록([...])은 같은 줄에서 닫아야 합니다")
    except yaml.YAMLError:
        pass    # 문법 오류는 load_yaml_node 에서 보고한다


def load_yaml_node(path, text, line_offset=0):
    """YAML 을 노드 트리로 읽는다(줄 번호 보존). 실패하면 None."""
    loader = yaml.SafeLoader(text)
    try:
        node = loader.get_single_node()
        check_yaml_subset(path, text, line_offset)
        return loader, node
    except yaml.YAMLError as e:
        line = line_offset + 1
        mark = getattr(e, "problem_mark", None)
        if mark is not None:
            line = line_offset + mark.line + 1
        err(path, line, "YAML 문법 오류: %s" % (getattr(e, "problem", None) or e))
        return None, None
    finally:
        loader.dispose()


def value(loader, node):
    return loader.construct_object(node, deep=True)


def line_of(node, offset=0):
    return offset + node.start_mark.line + 1


def mapping_items(node):
    """(키 문자열, 키 노드, 값 노드) 목록."""
    out = []
    for k, v in node.value:
        out.append((k.value if isinstance(k, yaml.ScalarNode) else None, k, v))
    return out


def check_mapping(path, node, allowed, what, offset=0):
    """매핑인지, 키 중복·미지원 키가 없는지 검사. {키: 값노드} 반환."""
    if not isinstance(node, yaml.MappingNode):
        err(path, line_of(node, offset), "%s 은(는) 키: 값 형태여야 합니다" % what)
        return None
    result = {}
    for key, knode, vnode in mapping_items(node):
        if key is None:
            err(path, line_of(knode, offset), "키는 문자열이어야 합니다")
            continue
        if key in result:
            err(path, line_of(knode, offset), "키 '%s' 가 중복되었습니다" % key)
            continue
        if key not in allowed:
            err(path, line_of(knode, offset),
                "%s 에 알 수 없는 키 '%s' (허용: %s)" % (what, key, ", ".join(sorted(allowed))))
        result[key] = vnode
    return result


# ---------------------------------------------------------------- subject.yml

def check_subject(path):
    """subject.yml 검사. 강의 번호 집합을 반환(실패 시 None)."""
    text = read_text(path)
    if text is None:
        return None
    loader, root = load_yaml_node(path, text)
    if root is None:
        if loader is not None:
            err(path, 1, "파일이 비어 있습니다")
        return None
    m = check_mapping(path, root, SUBJECT_KEYS, "subject.yml")
    if m is None:
        return None

    if "title" not in m:
        err(path, 1, "필수 키 'title' 이 없습니다")
    elif not is_text(value(loader, m["title"])):
        err(path, line_of(m["title"]), "'title' 은 비어 있지 않은 문자열이어야 합니다")

    for key, limit in STR_LIMITS.items():
        if key not in m:
            continue
        s = opt_str(loader, m[key])
        if s is None:
            err(path, line_of(m[key]), "'%s' 은 문자열이어야 합니다" % key)
        elif len(s) > limit:
            err(path, line_of(m[key]), "'%s' 은 %d자 이하여야 합니다 (지금 %d자)" % (key, limit, len(s)))
    for key in ("grade", "order"):
        if key in m and not is_int(value(loader, m[key])):
            err(path, line_of(m[key]), "'%s' 은 정수여야 합니다" % key)
    if "semester" in m and (isinstance(value(loader, m["semester"]), bool) or value(loader, m["semester"]) not in (1, 2)):
        err(path, line_of(m["semester"]), "'semester' 는 1 또는 2 여야 합니다")

    if "info_url" in m and opt_str(loader, m["info_url"]) and not INFO_URL_RE.match(opt_str(loader, m["info_url"])):
        err(path, line_of(m["info_url"]), "'info_url' 은 https://…knou.ac.kr/ 주소만 쓸 수 있습니다")
    if "evaluation" in m and value(loader, m["evaluation"]) is not None:
        ev = m["evaluation"]
        if not isinstance(ev, yaml.SequenceNode):
            err(path, line_of(ev), "'evaluation' 은 목록이어야 합니다")
        elif len(ev.value) > 10:
            err(path, line_of(ev), "'evaluation' 은 10줄까지만 쓸 수 있습니다")
        else:
            for item in ev.value:
                em = check_mapping(path, item, EVALUATION_KEYS, "evaluation 항목")
                if em is None:
                    continue
                if "type" not in em or not opt_str(loader, em["type"]):
                    err(path, line_of(item), "evaluation 항목에 'type'(평가 유형) 문자열이 필요합니다")
                for k in ("type", "method", "range", "note"):
                    if k not in em:
                        continue
                    s = opt_str(loader, em[k])
                    if s is None:
                        err(path, line_of(em[k]), "evaluation 의 '%s' 은 문자열이어야 합니다" % k)
                    elif len(s) > EVAL_LIMIT:
                        err(path, line_of(em[k]), "evaluation 의 '%s' 은 %d자 이하여야 합니다" % (k, EVAL_LIMIT))

    numbers = set()
    if "lectures" not in m:
        err(path, 1, "필수 키 'lectures' 가 없습니다")
        return numbers
    lec = m["lectures"]
    if not isinstance(lec, yaml.SequenceNode) or not lec.value:
        err(path, line_of(lec), "'lectures' 는 비어 있지 않은 목록이어야 합니다")
        return numbers
    prev = 0
    for item in lec.value:
        im = check_mapping(path, item, LECTURE_KEYS, "강의 항목")
        if im is None:
            continue
        ln = line_of(item)
        if "no" not in im:
            err(path, ln, "강의 항목에 'no' 가 없습니다")
        else:
            no = value(loader, im["no"])
            ln = line_of(im["no"])
            if not is_int(no) or not 1 <= no <= 99:
                err(path, ln, "'no' 는 1~99 정수여야 합니다")
            elif no in numbers:
                err(path, ln, "강의 번호 %d 이(가) 중복되었습니다" % no)
            else:
                if no < prev:
                    err(path, ln, "강의 번호는 오름차순이어야 합니다 (%d 다음에 %d)" % (prev, no))
                numbers.add(no)
                prev = max(prev, no)
        if "title" not in im:
            err(path, line_of(item), "강의 항목에 'title' 이 없습니다")
        elif not is_text(value(loader, im["title"])):
            err(path, line_of(im["title"]), "강의 'title' 은 비어 있지 않은 문자열이어야 합니다")
    return numbers


# ---------------------------------------------------------------- NN.md

def check_front_matter(path, lines):
    """머리말을 검사하고 본문 시작 줄 인덱스를 반환."""
    if not lines or lines[0].rstrip("\r\n") != "---":
        return 0
    end = None
    for i in range(1, len(lines)):
        if lines[i].rstrip("\r\n") == "---":
            end = i
            break
    if end is None:
        err(path, 1, "머리말 '---' 이 닫히지 않았습니다")
        return len(lines)
    text = "".join(lines[1:end])
    if text.strip() == "":
        return end + 1
    loader, root = load_yaml_node(path, text, line_offset=1)
    if root is None:
        return end + 1
    m = check_mapping(path, root, FRONT_KEYS, "머리말", offset=1)
    if m is None:
        return end + 1
    for key in ("title", "summary"):
        if key in m:
            v = value(loader, m[key])
            if not is_text(v):
                err(path, line_of(m[key], 1), "머리말 '%s' 은 비어 있지 않은 문자열이어야 합니다" % key)
            elif key == "summary" and "\n" in v.strip():
                err(path, line_of(m[key], 1), "머리말 'summary' 는 한 줄이어야 합니다")
    if "updated" in m:
        raw = m["updated"].value if isinstance(m["updated"], yaml.ScalarNode) else None
        ok = isinstance(raw, str) and DATE_RE.match(raw.strip())
        if ok:
            try:
                datetime.date.fromisoformat(raw.strip())
            except ValueError:
                ok = False
        if not ok:
            err(path, line_of(m["updated"], 1), "머리말 'updated' 는 YYYY-MM-DD 형식의 날짜여야 합니다")
    return end + 1


def check_image_ref(path, ln, ref, subject_dir):
    if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", ref) or ref.startswith("//"):
        err(path, ln, "외부 그림 주소는 쓸 수 없습니다: %s (images/... 상대 경로만 허용)" % ref)
        return
    if not ref.startswith("images/") or ".." in ref.split("/") or "\\" in ref:
        err(path, ln, "그림 경로는 images/... 상대 경로여야 합니다: %s" % ref)
        return
    if "?" in ref or "#" in ref:
        err(path, ln, "그림 경로에 ? 나 # 를 붙일 수 없습니다: %s" % ref)
        return
    segs = ref.split("/")[1:]
    if not segs or len(segs) > IMG_MAX_DEPTH or ".." in ref \
            or not all(IMG_SEG_RE.match(s) for s in segs):
        err(path, ln, "그림 경로는 영문·숫자·_ . - 만 쓰고 images/ 아래 %d단계까지만 둘 수 있습니다: %s"
            % (IMG_MAX_DEPTH, ref))
        return
    clean = ref
    if os.path.splitext(clean)[1].lower() not in IMAGE_EXTS:
        err(path, ln, "지원하지 않는 그림 형식입니다: %s (png, jpg, webp, svg)" % ref)
    if not os.path.isfile(os.path.join(subject_dir, clean)):
        err(path, ln, "그림 파일이 없습니다: %s" % ref)


def check_note(path, subject_dir):
    text = read_text(path)
    if text is None:
        return
    lines = text.splitlines(True)
    start = check_front_matter(path, lines)

    fence = None          # 열린 코드 블록의 울타리 문자열
    callout_line = None   # 열린 강조 상자의 줄 번호
    for i in range(start, len(lines)):
        ln = i + 1
        line = lines[i].rstrip("\r\n")
        fm = FENCE_RE.match(line)
        if fence is not None:
            if fm and fm.group(1)[0] == fence[0] and len(fm.group(1)) >= len(fence) \
                    and line.strip() == fm.group(1):
                fence = None
            continue
        if fm:
            fence = fm.group(1)
            continue

        cm = CALLOUT_RE.match(line)
        if cm:
            rest = cm.group(1).strip()
            if rest == "":
                if callout_line is None:
                    err(path, ln, "여는 줄 없이 강조 상자 닫는 ':::' 가 있습니다")
                callout_line = None
            else:
                ctype = rest.split(None, 1)[0]
                if callout_line is not None:
                    err(path, ln, "강조 상자는 겹쳐 쓸 수 없습니다 (%d줄에서 연 상자가 닫히지 않음)" % callout_line)
                if ctype not in CALLOUT_TYPES:
                    err(path, ln, "알 수 없는 강조 상자 종류 '%s' (허용: %s)"
                        % (ctype, ", ".join(sorted(CALLOUT_TYPES))))
                callout_line = ln
            continue

        check_raw_tag(path, ln, line, "본문")
        for rx in (MD_IMG_RE, HTML_IMG_RE):
            for ref in rx.findall(line):
                check_image_ref(path, ln, ref, subject_dir)
        rd = REF_DEF_RE.match(line)
        if rd and os.path.splitext(rd.group(1).split("?")[0])[1].lower() in IMAGE_EXTS:
            check_image_ref(path, ln, rd.group(1), subject_dir)

    if fence is not None:
        err(path, len(lines), "코드 블록(%s)이 닫히지 않았습니다" % fence)
    if callout_line is not None:
        err(path, callout_line, "강조 상자가 ':::' 로 닫히지 않았습니다")


# ---------------------------------------------------------------- NN.quiz.yml

def check_quiz(path):
    """문제 수를 반환."""
    text = read_text(path)
    if text is None:
        return None
    loader, root = load_yaml_node(path, text)
    if root is None:
        if loader is not None:
            err(path, 1, "파일이 비어 있습니다")
        return 0
    m = check_mapping(path, root, {"questions"}, "퀴즈 파일")
    if m is None:
        return 0
    if "questions" not in m:
        err(path, 1, "필수 키 'questions' 가 없습니다")
        return 0
    qs = m["questions"]
    if not isinstance(qs, yaml.SequenceNode) or not qs.value:
        err(path, line_of(qs), "'questions' 는 비어 있지 않은 목록이어야 합니다")
        return 0

    ids = {}
    for qnode in qs.value:
        q = check_mapping(path, qnode, QUESTION_KEYS, "문제")
        if q is None:
            continue
        qln = line_of(qnode)
        for key in ("id", "question", "choices", "answer", "explanation"):
            if key not in q:
                err(path, qln, "문제에 필수 키 '%s' 가 없습니다" % key)

        if "id" in q:
            qid = value(loader, q["id"])
            ln = line_of(q["id"])
            if not isinstance(qid, str) or not QID_RE.match(qid):
                err(path, ln, "id '%s' 는 영문 소문자·숫자·하이픈 1~40자여야 합니다" % (qid,))
            elif qid in ids:
                err(path, ln, "id '%s' 가 중복되었습니다 (%d줄)" % (qid, ids[qid]))
            else:
                ids[qid] = ln

        for key in ("question", "explanation"):
            if key in q and not is_text(value(loader, q[key])):
                err(path, line_of(q[key]), "'%s' 는 비어 있지 않은 문자열이어야 합니다" % key)
            elif key in q:
                check_raw_tag(path, line_of(q[key]), value(loader, q[key]), "문제" if key == "question" else "풀이")

        n_choices = None
        if "choices" in q:
            cnode = q["choices"]
            if not isinstance(cnode, yaml.SequenceNode):
                err(path, line_of(cnode), "'choices' 는 목록이어야 합니다")
            else:
                n_choices = len(cnode.value)
                if not 2 <= n_choices <= 5:
                    err(path, line_of(cnode), "보기는 2~5개여야 합니다 (현재 %d개)" % n_choices)
                for c in cnode.value:
                    if not isinstance(c, yaml.ScalarNode):
                        err(path, line_of(c), "보기는 한 줄 텍스트여야 합니다")
                        continue
                    cv = value(loader, c)
                    if cv is None or isinstance(cv, bool) or str(cv).strip() == "":
                        err(path, line_of(c), "보기가 비어 있거나 잘못되었습니다 (따옴표로 감싸 보세요)")
                    else:
                        check_raw_tag(path, line_of(c), cv, "보기")

        if "answer" in q:
            a = value(loader, q["answer"])
            ln = line_of(q["answer"])
            if not is_int(a):
                err(path, ln, "'answer' 는 정수(1부터 세는 보기 번호)여야 합니다")
            elif n_choices is not None and not 1 <= a <= n_choices:
                err(path, ln, "'answer' %d 이(가) 보기 범위(1~%d)를 벗어났습니다" % (a, n_choices))

        if "concept" in q and not is_text(value(loader, q["concept"])):
            err(path, line_of(q["concept"]), "'concept' 은 문자열이어야 합니다")
        elif "concept" in q and EXAM_WORDS.search(str(value(loader, q["concept"]))):
            err(path, line_of(q["concept"]), "'concept' 에는 이 문제가 다루는 개념만 적습니다. 시험·기출과 잇는 말(기출, 기말, 단골, 자주 나오는 … )은 쓰지 않습니다")
        if "difficulty" in q:
            d = value(loader, q["difficulty"])
            if not is_int(d) or not 1 <= d <= 3:
                err(path, line_of(q["difficulty"]), "'difficulty' 는 1~3 정수여야 합니다")
    return len(qs.value)


# ---------------------------------------------------------------- 과목 디렉터리

def check_images_dir(images_dir, rel):
    for dirpath, dirnames, filenames in os.walk(images_dir):
        for name in filenames:
            if name.startswith("."):
                continue
            sub = os.path.relpath(os.path.join(dirpath, name), images_dir).replace(os.sep, "/")
            p = rel + "/" + sub
            if os.path.splitext(name)[1].lower() not in IMAGE_EXTS:
                err(p, 0, "images/ 에는 png, jpg, webp, svg 파일만 둘 수 있습니다")
            segs = sub.split("/")
            if len(segs) > IMG_MAX_DEPTH or ".." in sub \
                    or not all(IMG_SEG_RE.match(s) for s in segs):
                err(p, 0, "그림 파일·폴더 이름은 영문·숫자·_ . - 만 쓰고(.. 금지) images/ 아래 %d단계까지만 둘 수 있습니다"
                    % IMG_MAX_DEPTH)


def main():
    root = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else
                           os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    subjects_dir = os.path.join(root, "subjects")
    stats = {"subjects": 0, "archived": 0, "notes": 0, "quizzes": 0, "questions": 0}
    seen = {}

    if not os.path.isdir(subjects_dir):
        err("subjects", 0, "subjects/ 디렉터리가 없습니다")
    # subjects/ = 지금 과목, archive/ = 교육과정에서 빠진 과목 (형식은 같음)
    for top in ("subjects", "archive"):
        top_dir = os.path.join(root, top)
        if not os.path.isdir(top_dir):
            continue
        for slug in sorted(os.listdir(top_dir)):
            sdir = os.path.join(top_dir, slug)
            rel = top + "/" + slug
            if slug.startswith("."):
                continue
            if not os.path.isdir(sdir):
                if slug != "README.md":
                    err(rel, 0, "%s/ 아래에는 과목 디렉터리만 둘 수 있습니다" % top)
                continue
            if not SLUG_RE.match(slug):
                err(rel, 0, "과목 이름 '%s' 은 영문 소문자·숫자·하이픈 2~40자여야 합니다" % slug)
            if slug in seen:
                err(rel, 0, "같은 과목 '%s' 이 %s/ 에도 있습니다. 한쪽만 두세요" % (slug, seen[slug]))
                continue
            seen[slug] = top
            subj = os.path.join(sdir, "subject.yml")
            if not os.path.isfile(subj):
                err(rel + "/subject.yml", 0, "subject.yml 이 없습니다")
                lectures = None
            else:
                # 경로 표시는 상대 경로로, 읽기는 절대 경로로
                lectures = _with_rel(check_subject, subj, rel + "/subject.yml")
            stats["archived" if top == "archive" else "subjects"] += 1

            for name in sorted(os.listdir(sdir)):
                fpath = os.path.join(sdir, name)
                frel = rel + "/" + name
                if name.startswith(".") or name == "subject.yml":
                    continue
                if name == "images":
                    if os.path.isdir(fpath):
                        check_images_dir(fpath, frel)
                    else:
                        err(frel, 0, "images 는 디렉터리여야 합니다")
                    continue
                nm, qm = NOTE_RE.match(name), QUIZ_RE.match(name)
                if not (nm or qm) or not os.path.isfile(fpath):
                    err(frel, 0, "알 수 없는 파일입니다 (subject.yml, NN.md, NN.quiz.yml, images/ 만 허용)")
                    continue
                no = int((nm or qm).group(1))
                if qm and no == 0:
                    err(frel, 0, "00 에는 퀴즈를 둘 수 없습니다")
                    continue
                if no != 0 and lectures is not None and no not in lectures:
                    err(frel, 0, "%d강이 subject.yml 의 lectures 에 없습니다" % no)
                if nm:
                    _with_rel(lambda p, sd=sdir: check_note(p, sd), fpath, frel)
                    stats["notes"] += 1
                else:
                    stats["questions"] += _with_rel(check_quiz, fpath, frel) or 0
                    stats["quizzes"] += 1

    if errors:
        for path, line, msg in errors:
            print("%s:%d: %s" % (path, line, msg))
        print("\n문제 %d건을 찾았습니다." % len(errors))
        return 1
    print("검사 통과: 과목 %(subjects)d개 (아카이브 %(archived)d개), 노트 %(notes)d개, 퀴즈 파일 %(quizzes)d개, 문제 %(questions)d개" % stats)
    return 0


def _with_rel(fn, abspath, relpath):
    """fn(abspath) 를 실행하되 오류 메시지의 경로는 relpath 로 바꾼다."""
    start = len(errors)
    result = fn(abspath)
    for i in range(start, len(errors)):
        p, ln, msg = errors[i]
        if p == abspath:
            errors[i] = (relpath, ln, msg)
    return result


if __name__ == "__main__":
    sys.exit(main())
