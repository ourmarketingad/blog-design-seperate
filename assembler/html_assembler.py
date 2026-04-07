"""메인 HTML 조립 엔진"""
from assembler.id_generator import IdGenerator
from assembler.style_configs import STYLE_CONFIGS
from assembler import templates as T


# 종결어미 꼬리 — 이것만 단독 text 요소면 앞 요소에 병합
TAIL_ONLY_TOKENS = (
    "입니다.", "합니다.", "됩니다.", "있습니다.", "없습니다.",
    "거죠.", "겁니다.", "이죠.", "이에요.", "예요.",
    "싶으셨던 거죠.", "이었습니다.", "였습니다.",
    "드립니다.", "드리겠습니다.", "봅니다.",
)

# 패턴 B 강등 대상 스타일 (문장 전체 강조)
EMPHASIS_STYLES = {"bold", "accent_bold", "highlight_bold", "italic_bold",
                   "accent_italic_bold", "highlight_italic_bold",
                   "fs19_italic_bold", "accent_nobold"}

# 종결어미 패턴 (패턴 B 감지용)
SENTENCE_ENDINGS = ("입니다.", "입니다", "습니다.", "습니다", "됩니다.", "됩니다",
                    "합니다.", "합니다", "있습니다.", "없습니다.", "아닙니다.",
                    "거죠.", "겁니다.", "것입니다.", "신호입니다.", "이에요.", "예요.")

# 노란 하이라이트 금지 서술부 꼬리
HIGHLIGHT_FORBIDDEN_TAILS = ("입니다", "습니다", "됩니다", "합니다", "있습니다",
                              "없습니다", "아닙니다", "것입니다", "이에요", "예요",
                              "거죠", "겁니다", "이어지는 겁니다", "이어집니다")

# 한국어 조사 — 이걸로 시작하는 세그먼트 앞에는 공백 넣지 않음
KOREAN_PARTICLES_START = (
    "은", "는", "이", "가", "을", "를", "의", "에", "로", "으로",
    "과", "와", "도", "만", "까지", "부터", "에서", "에게", "한테",
    "께서", "께", "씩", "마다", "이나", "나", "라도", "조차", "처럼",
    "보다", "만큼", "라고", "이라고", "이란", "란", "라는", "이라는",
    "입니다", "이에요", "예요", "이며", "며", "이고", "고",
    "합니다", "했습니다", "됩니다", "되었습니다", "드립니다", "드리겠습니다",
    "시는", "시다", "시며", "하는", "하고", "해서", "하여", "하면", "한다",
)


def _is_hangul(ch):
    return "\uac00" <= ch <= "\ud7a3"


def _fix_segment_spacing(elem):
    """세그먼트 사이 공백 복원.
    앞 세그먼트 끝과 뒤 세그먼트 시작이 모두 한글이고, 뒤가 조사로 시작하지 않으면
    앞 세그먼트 끝에 공백 추가.
    """
    if elem.get("type") != "text":
        return elem
    segs = elem.get("segments", [])
    for i in range(len(segs) - 1):
        cur = segs[i]
        nxt = segs[i + 1]
        cur_text = cur.get("text", "")
        nxt_text = nxt.get("text", "")
        if not cur_text or not nxt_text:
            continue
        # 이미 공백 경계가 있으면 skip
        if cur_text.endswith((" ", "\t", "\n")) or nxt_text.startswith((" ", "\t", "\n")):
            continue
        last = cur_text[-1]
        first = nxt_text[0]
        if not (_is_hangul(last) and _is_hangul(first)):
            continue
        # 뒤 세그먼트가 조사로 시작하면 공백 넣지 않음
        if any(nxt_text.startswith(p) for p in KOREAN_PARTICLES_START):
            continue
        # 공백 삽입
        cur["text"] = cur_text + " "
    return elem


def _get_text(elem):
    """text 요소의 전체 텍스트 추출"""
    if elem.get("type") != "text":
        return ""
    segs = elem.get("segments", [])
    return "".join(s.get("text", "") for s in segs).strip()


def _scrub_long_emphasis_segments(elem, max_len=11):
    """text 요소 내 모든 강조 세그먼트를 검사.
    강조 세그먼트의 텍스트가 max_len(기본 11자)를 초과하면 normal로 강등.
    단일/복수 세그먼트 구조 모두 처리.
    """
    if elem.get("type") != "text":
        return elem
    for seg in elem.get("segments", []):
        if seg.get("style") not in EMPHASIS_STYLES:
            continue
        text = seg.get("text", "").strip()
        # 실제 한글/영문 글자 수 기준 (공백·구두점 제외)
        char_count = sum(1 for c in text if c.isalnum() or _is_hangul(c))
        if char_count > max_len:
            seg["style"] = "normal"
    return elem


def _demote_to_plain(elem):
    """패턴 B 요소를 완전 평문으로 강등.
    단일 강조 세그먼트를 normal로 변경. 의미 없는 2어절 키워드 강조 대신
    아예 강조를 제거하는 것이 더 자연스러움.
    """
    if elem.get("type") != "text":
        return elem
    segs = elem.get("segments", [])
    if len(segs) != 1:
        return elem
    seg = segs[0]
    if seg.get("style") in EMPHASIS_STYLES:
        seg["style"] = "normal"
    return elem


# 조사로 시작하는 음절 패턴 — 나열 확장 시 "여기부터는 흡수 안 함"
LIST_STOP_PARTICLES = (
    "이", "가", "을", "를", "은", "는", "에", "의", "도", "과", "와",
    "로", "으로", "에서", "까지", "만", "부터", "이나", "나", "처럼",
    "이라", "라",
)


def _extend_list_emphasis(elem):
    """쉼표 나열 중간에 끊긴 강조를 다음 명사까지 확장.
    예: [bold "뻐근함, 두통,"] + [normal " 어지러움이 이어지는 겁니다."]
    →  [bold "뻐근함, 두통, 어지러움"] + [normal "이 이어지는 겁니다."]
    """
    if elem.get("type") != "text":
        return elem
    segs = elem.get("segments", [])
    if len(segs) < 2:
        return elem

    new_segs = []
    i = 0
    while i < len(segs):
        cur = segs[i]
        cur_text = cur.get("text", "")
        cur_style = cur.get("style")
        # 강조 세그먼트가 쉼표로 끝나고 다음이 normal이면 확장 시도
        if (cur_style in EMPHASIS_STYLES and cur_text.rstrip().endswith(",")
                and i + 1 < len(segs) and segs[i + 1].get("style") == "normal"):
            nxt = segs[i + 1]
            nxt_text = nxt.get("text", "")
            # 다음 normal의 첫 어절 찾기
            stripped = nxt_text.lstrip()
            leading_space = nxt_text[:len(nxt_text) - len(stripped)]
            if stripped:
                words = stripped.split(" ", 1)
                first_word = words[0]
                rest = (" " + words[1]) if len(words) > 1 else ""
                # 첫 어절에서 조사 분리: 명사 + 조사 꼬리
                absorbed_noun = first_word
                tail = ""
                # 조사가 가장 긴 것부터 매칭
                for p in sorted(LIST_STOP_PARTICLES, key=len, reverse=True):
                    if first_word.endswith(p) and len(first_word) > len(p):
                        absorbed_noun = first_word[:-len(p)]
                        tail = p
                        break
                # 구두점 제거
                absorbed_noun_clean = absorbed_noun.rstrip(".,!?")
                punct = absorbed_noun[len(absorbed_noun_clean):]
                if absorbed_noun_clean:
                    # 강조 세그먼트에 " 명사" 추가
                    cur["text"] = cur_text.rstrip() + " " + absorbed_noun_clean
                    # normal 세그먼트는 남은 조사+꼬리+rest
                    remaining = punct + tail + rest
                    if remaining:
                        nxt["text"] = remaining
                        new_segs.append(cur)
                        new_segs.append(nxt)
                    else:
                        new_segs.append(cur)
                    i += 2
                    continue
        new_segs.append(cur)
        i += 1

    elem["segments"] = new_segs
    return elem


CHECK_MARKS = ("✓", "✔", "☑", "※", "▶", "■", "●")


def _starts_with_check(elem):
    if elem.get("type") != "text":
        return False
    segs = elem.get("segments", [])
    if not segs:
        return False
    first = segs[0].get("text", "").lstrip()
    return first.startswith(CHECK_MARKS)


def _normalize_checklist_styles(elements):
    """✓ 체크리스트 항목들의 강조 스타일을 다수결로 통일.
    - 인용구(quote_*)/hr을 섹션 구분으로 사용
    - 같은 섹션 내 ✓ 항목이 2개 이상이면 그룹 (사이에 설명문·blank·사진 있어도 OK)
    - 그룹 내 각 항목의 강조 스타일 다수결 → 통일
    - 동률 시 highlight_bold > bold > accent_bold 우선
    """
    groups = []
    current = []
    for i, elem in enumerate(elements):
        etype = elem.get("type", "")
        if etype.startswith("quote_") or etype == "hr":
            if len(current) >= 2:
                groups.append(current)
            current = []
        elif _starts_with_check(elem):
            current.append(i)
    if len(current) >= 2:
        groups.append(current)

    # 각 그룹 내 스타일 통일
    priority = ["highlight_bold", "bold", "accent_bold"]
    for group in groups:
        # 각 항목의 강조 스타일 수집 (normal 제외)
        style_counts = {}
        for idx in group:
            segs = elements[idx].get("segments", [])
            for seg in segs:
                s = seg.get("style")
                if s in EMPHASIS_STYLES:
                    style_counts[s] = style_counts.get(s, 0) + 1
        if not style_counts:
            continue
        # 다수결 (동률 시 priority 순서)
        max_count = max(style_counts.values())
        candidates = [s for s, c in style_counts.items() if c == max_count]
        target_style = None
        for p in priority:
            if p in candidates:
                target_style = p
                break
        if target_style is None:
            target_style = candidates[0]
        # 적용
        for idx in group:
            segs = elements[idx].get("segments", [])
            for seg in segs:
                if seg.get("style") in EMPHASIS_STYLES:
                    seg["style"] = target_style
    return elements


def _fix_checkmark_spacing(elem):
    """✓ 뒤에 공백이 없으면 자동 삽입 (segment 내부 및 경계 모두)"""
    if elem.get("type") != "text":
        return elem
    CHECK_CHARS = ("✓", "✔", "※", "▶", "※", "■", "●")
    for seg in elem.get("segments", []):
        text = seg.get("text", "")
        if not text:
            continue
        # segment 내부: ✓X → ✓ X
        import re as _re
        text = _re.sub(r"([" + "".join(CHECK_CHARS) + r"])(\S)", r"\1 \2", text)
        seg["text"] = text
    return elem


def _scrub_highlight_verbs(elem):
    """highlight_bold 세그먼트에 서술부 꼬리가 들어갔으면 normal로 강등"""
    if elem.get("type") != "text":
        return elem
    for seg in elem.get("segments", []):
        if seg.get("style") == "highlight_bold":
            text = seg.get("text", "").strip().rstrip(".").rstrip("…")
            if text.endswith(HIGHLIGHT_FORBIDDEN_TAILS):
                seg["style"] = "normal"
    return elem


def post_process(elements):
    """LLM JSON 출력을 조립 전 정규화.
    1) 종결어미 꼬리만 떼낸 text 요소를 앞 요소에 병합
    2) 연속 blank count 합산 & 상한 4
    3) 패턴 B 글당 쿼터(5회) 초과 시 키워드로 강등
    4) 연속 패턴 B 2개째 이후는 키워드로 강등 (연속 금지)
    5) highlight_bold 서술부 금지 검증
    """
    if not isinstance(elements, list):
        return elements

    # 1) 꼬리 병합: 현재 text 요소가 꼬리 토큰뿐이면 직전 text에 붙임
    merged = []
    for elem in elements:
        if elem.get("type") == "text":
            text = _get_text(elem)
            # 꼬리 토큰 (10자 이하 + 꼬리 목록 매칭)
            if text and len(text) <= 12 and text in TAIL_ONLY_TOKENS:
                # 직전 요소가 text면 거기에 병합
                if merged and merged[-1].get("type") == "text":
                    prev_segs = merged[-1].get("segments", [])
                    # 마지막 세그먼트가 normal이면 합치고, 아니면 normal 세그먼트 추가
                    if prev_segs and prev_segs[-1].get("style") == "normal":
                        prev_segs[-1]["text"] = prev_segs[-1]["text"].rstrip() + " " + text
                    else:
                        prev_segs.append({"style": "normal", "text": " " + text})
                    continue
                # 직전이 blank면 blank를 건너뛰고 그 앞 text에 병합 시도
                if len(merged) >= 2 and merged[-1].get("type") == "blank" and merged[-2].get("type") == "text":
                    prev_segs = merged[-2].get("segments", [])
                    if prev_segs and prev_segs[-1].get("style") == "normal":
                        prev_segs[-1]["text"] = prev_segs[-1]["text"].rstrip() + " " + text
                    else:
                        prev_segs.append({"style": "normal", "text": " " + text})
                    # blank 제거
                    merged.pop()
                    continue
        merged.append(elem)

    # 2) 연속 blank count 합산 & 상한 4
    normalized = []
    for elem in merged:
        if elem.get("type") == "blank":
            count = min(elem.get("count", 2), 4)
            # 직전이 blank면 병합
            if normalized and normalized[-1].get("type") == "blank":
                total = normalized[-1].get("count", 2) + count
                normalized[-1]["count"] = min(total, 4)
                continue
            normalized.append({"type": "blank", "count": count})
        else:
            normalized.append(elem)

    # 3) highlight_bold 서술부 꼬리 강등
    for elem in normalized:
        _scrub_highlight_verbs(elem)

    # 3.3) 나열 강조 자동 확장 (뻐근함, 두통, → 뻐근함, 두통, 어지러움)
    for elem in normalized:
        _extend_list_emphasis(elem)

    # 3.5) 세그먼트 공백 복원 (한글 경계에서 누락된 공백 자동 삽입)
    for elem in normalized:
        _fix_segment_spacing(elem)

    # 3.7) ✓ 체크마크 뒤 공백 자동 삽입
    for elem in normalized:
        _fix_checkmark_spacing(elem)

    # 4) 긴 강조 세그먼트 자동 강등 (세그먼트 단위, 11자 초과)
    for elem in normalized:
        _scrub_long_emphasis_segments(elem, max_len=11)

    # 4.5) 연속 체크리스트 항목 스타일 통일 (다수결)
    _normalize_checklist_styles(normalized)

    # 5) 서로 다른 문장 사이 blank 자동 삽입
    # 앞 text의 마지막 세그먼트가 문장 종결부호(. ? ! 다)로 끝나고 다음이 또 text면 blank 삽입
    spaced = []
    for elem in normalized:
        if (elem.get("type") == "text" and spaced
                and spaced[-1].get("type") == "text"):
            prev = spaced[-1]
            prev_segs = prev.get("segments", [])
            prev_text = "".join(s.get("text", "") for s in prev_segs).rstrip()
            if prev_text and (prev_text[-1] in ".?!" or prev_text.endswith("다")):
                spaced.append({"type": "blank", "count": 2})
        spaced.append(elem)

    return spaced


def assemble_html(json_data, style, accent_color="", highlight_color=""):
    """JSON 중간 데이터를 SE HTML로 조립"""
    # 후처리 적용
    if isinstance(json_data, dict) and "elements" in json_data:
        json_data = {**json_data, "elements": post_process(json_data["elements"])}

    cfg = STYLE_CONFIGS[style].copy()

    # 색상 치환: 기본값이면 스타일 원래 색상 사용
    if not accent_color:
        accent_color = cfg["accent_color"]
    if not highlight_color:
        highlight_color = cfg["highlight_color"]

    id_gen = IdGenerator()
    elements = json_data.get("elements", [])
    output_parts = []

    # 텍스트/빈줄 버퍼 (텍스트 컴포넌트 그룹핑)
    text_buffer = []

    def flush_text_buffer():
        """버퍼에 쌓인 문단들을 하나의 텍스트 컴포넌트로 출력"""
        nonlocal text_buffer
        if text_buffer:
            output_parts.append(T.make_text_component(text_buffer, id_gen))
            text_buffer = []

    for elem in elements:
        elem_type = elem.get("type", "")

        if elem_type == "text":
            # 문단: 세그먼트 배열을 <p> 태그로
            segments = elem.get("segments", [{"style": "normal", "text": elem.get("text", "")}])
            align = elem.get("align", None)
            p_html = T.make_paragraph(segments, cfg, id_gen, accent_color, highlight_color, align=align)
            text_buffer.append(p_html)

        elif elem_type == "blank":
            count = elem.get("count", cfg["default_spacing"])
            for _ in range(count):
                text_buffer.append(T.make_blank_line(cfg, id_gen, accent_color, highlight_color))

        elif elem_type == "photo":
            flush_text_buffer()
            output_parts.append(T.make_photo(cfg))

        elif elem_type == "quote_default":
            flush_text_buffer()
            output_parts.append(T.make_quote_default(elem["text"], cfg, id_gen, accent_color))

        elif elem_type == "quote_default_with_cite":
            flush_text_buffer()
            output_parts.append(T.make_quote_default_with_cite(
                elem["quotes"], elem["cite"], cfg, id_gen, accent_color
            ))

        elif elem_type == "quote_underline":
            flush_text_buffer()
            output_parts.append(T.make_quote_underline(elem["text"], cfg, id_gen))

        elif elem_type == "quote_line":
            flush_text_buffer()
            output_parts.append(T.make_quote_line(elem["text"], cfg, id_gen))

        elif elem_type == "hr":
            flush_text_buffer()
            output_parts.append(T.make_hr(cfg, id_gen))

        elif elem_type == "related_posts":
            flush_text_buffer()
            titles = elem.get("titles", ["{관련글제목1}", "{관련글제목2}"])
            output_parts.append(T.make_related_posts(titles, cfg, id_gen, accent_color, highlight_color))

        elif elem_type == "cta_table":
            flush_text_buffer()
            if cfg["has_cta_table"]:
                output_parts.append(T.make_cta_table(cfg, id_gen, accent_color))

    # 남은 버퍼 플러시
    flush_text_buffer()

    # 최종 조립
    inner = "\n".join(output_parts)
    return f'<div class="se-main-container">\n{inner}\n</div>'
