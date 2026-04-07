"""HTML 템플릿 렌더링 함수 — XML 지침과 1:1 일치"""


def make_span(text, cfg, segment_style, id_gen, accent_color, highlight_color):
    """세그먼트 스타일에 따른 <span> 태그 생성"""
    sid = id_gen.next()
    fs = cfg["fs_class"]
    ff = cfg["ff_class"]
    fi = cfg["font_size_inline"]
    omit_color = cfg.get("omit_default_color", False)

    # 기본 검정색 (omit_default_color가 True면 색상 자체를 빼버림)
    base_color = "" if omit_color else "color:#000000;"
    accent_color_str = f"color:{accent_color};"
    highlight_color_str = f"color:#000000;background-color:{highlight_color};" if not omit_color else f"background-color:{highlight_color};"

    # 스타일별 매핑: (inline_style, class_override, open_tag, close_tag)
    style_map = {
        "normal": (f"{fi}{base_color}", f"{fs} {ff}   ", "", ""),
        "bold": (f"{fi}{base_color}", f"{fs} {ff}   ", "<b>", "</b>"),
        "accent_bold": (f"{fi}{accent_color_str}", f"{fs} {ff}   ", "<b>", "</b>"),
        "highlight_bold": (f"{fi}{highlight_color_str}", f"{fs} {ff}   ", "<b>", "</b>"),
        "accent_italic_bold": (f"{fi}{accent_color_str}", f"{fs} {ff}   ", "<i><b>", "</b></i>"),
        "highlight_italic_bold": (f"{fi}{highlight_color_str}", f"{fs} {ff}   ", "<i><b>", "</b></i>"),
        "italic_bold": (f"{fi}", f"{fs} {ff}   ", "<i><b>", "</b></i>"),
        "italic": (f"{fi}", f"{fs} {ff} se-weight-unset  ", "<i>", "</i>"),
        "fs19_italic_bold": (f"font-size:19px;color:#000000;", f"se-fs-fs19 {ff}   ", "<i><b>", "</b></i>"),
        "fs19_bold": (f"font-size:19px;", f"se-fs-fs19 {ff}   ", "<b>", "</b>"),
        "fs16_bold": (f"font-size:16px;color:#000000;", f"se-fs-fs16 {ff}   ", "<b>", "</b>"),
        "fs16_normal": (f"font-size:16px;color:#000000;", f"se-fs-fs16 {ff}   ", "", ""),
        "accent_nobold": (f"{fi}{accent_color_str}", f"{fs} {ff}   ", "", ""),
    }

    inline, cls, open_t, close_t = style_map.get(segment_style, style_map["normal"])
    return f'<span style="{inline}" class="{cls}" id="{sid}">{open_t}{text}{close_t}</span>'


def make_paragraph(segments, cfg, id_gen, accent_color, highlight_color, align=None):
    """문단 <p> 태그 생성"""
    pid = id_gen.next()
    if align is None:
        align = cfg["align_default"]

    omit_align_inline = cfg.get("omit_text_align_inline", False)
    line_height = cfg["line_height"]

    if align == "center":
        align_class = "se-text-paragraph-align-center "
        if omit_align_inline:
            # 본큐어: style="" 만
            align_style = line_height
        else:
            align_style = f'{line_height}text-align:center;' if line_height else "text-align:center;"
    else:
        align_class = "se-text-paragraph-align- "
        align_style = line_height

    spans_html = "".join(
        make_span(seg["text"], cfg, seg["style"], id_gen, accent_color, highlight_color)
        for seg in segments
    )

    p_html = f'<!-- SE-TEXT {{ --><p class="se-text-paragraph {align_class}" style="{align_style}" id="{pid}">{spans_html}</p><!-- }} SE-TEXT -->'

    if cfg["center_wrap"] and align == "center":
        p_html = f"<center>{p_html}</center>"

    return p_html


def make_blank_line(cfg, id_gen, accent_color, highlight_color):
    """빈 줄 (U+200B)"""
    return make_paragraph(
        [{"style": "normal", "text": "\u200b"}],
        cfg, id_gen, accent_color, highlight_color
    )


def make_text_component(paragraphs_html, id_gen):
    """텍스트 컴포넌트 래핑"""
    cid = id_gen.next()
    inner = "\n                ".join(paragraphs_html)
    return f"""<div class="se-component se-text se-l-default" id="{cid}">
    <div class="se-component-content">
        <div class="se-section se-section-text se-l-default">
            <div class="se-module se-module-text">
                {inner}
            </div>
        </div>
    </div>
    <script type="text/data" class="__se_module_data" data-module-v2='{{"type":"v2_text","id":"{cid}","data":{{"ctype":"text"}}}}'></script>
</div>"""


def make_photo(cfg=None):
    """사진 플레이스홀더 (본큐어는 <center> 래핑)"""
    photo = '<div class="photo-placeholder">(사진)</div>'
    if cfg and cfg.get("photo_center_wrap", False):
        photo = f"<center>{photo}</center>"
    return photo


def _build_quote_color_style(cfg, accent_color):
    """인용블록 내부 span의 style 속성 생성"""
    qfi = cfg.get("quote_font_size_inline", "")

    if cfg["quote_default_text_color"] == "accent":
        color = accent_color
    elif cfg["quote_default_text_color"]:
        color = cfg["quote_default_text_color"]
    else:
        color = ""

    if color:
        return f'{qfi}color:{color};'
    return qfi


def make_quote_default(text, cfg, id_gen, accent_color):
    """se-l-default 인용블록 (단일 텍스트)"""
    cid = id_gen.next()
    pid = id_gen.next()
    sid = id_gen.next()

    color_style = _build_quote_color_style(cfg, accent_color)
    use_bold = cfg.get("quote_default_bold", True)
    open_tag = "<b>" if use_bold else ""
    close_tag = "</b>" if use_bold else ""

    return f"""<div class="se-component se-quotation se-l-default" id="{cid}">
    <div class="se-component-content">
        <div class="se-section se-section-quotation se-l-default">
            <blockquote class="se-quotation-container">
                <div class="se-module se-module-text se-quote"><!-- SE-TEXT {{ --><p class="se-text-paragraph se-text-paragraph-align- " style="" id="{pid}"><span style="{color_style}" class="{cfg['quote_fs_class']} {cfg['quote_ff_class']}" id="{sid}">{open_tag}{text}{close_tag}</span></p><!-- }} SE-TEXT --></div>
            </blockquote>
        </div>
    </div>
</div>"""


def make_quote_default_with_cite(quotes, cite, cfg, id_gen, accent_color):
    """se-l-default 인용블록 + se-cite (여러 환자 인용 + 키워드)"""
    cid = id_gen.next()

    color_style = _build_quote_color_style(cfg, accent_color)
    use_bold = cfg.get("quote_default_bold", True)
    open_tag = "<b>" if use_bold else ""
    close_tag = "</b>" if use_bold else ""

    # se-quote 내부: 각 인용문 사이에 빈줄 1개
    quote_ps = []
    for i, q in enumerate(quotes):
        pid = id_gen.next()
        sid = id_gen.next()
        quote_ps.append(
            f'<!-- SE-TEXT {{ --><p class="se-text-paragraph se-text-paragraph-align- " style="" id="{pid}">'
            f'<span style="{color_style}" class="{cfg["quote_fs_class"]} {cfg["quote_ff_class"]}" id="{sid}">{open_tag}{q}{close_tag}</span>'
            f'</p><!-- }} SE-TEXT -->'
        )
        # 마지막이 아니면 빈줄 추가
        if i < len(quotes) - 1:
            bpid = id_gen.next()
            bsid = id_gen.next()
            quote_ps.append(
                f'<!-- SE-TEXT {{ --><p class="se-text-paragraph se-text-paragraph-align- " style="" id="{bpid}">'
                f'<span style="{color_style}" class="{cfg["quote_fs_class"]} {cfg["quote_ff_class"]}" id="{bsid}">{open_tag}\u200b{close_tag}</span>'
                f'</p><!-- }} SE-TEXT -->'
            )

    quote_html = "".join(quote_ps)

    # se-cite
    cite_pid = id_gen.next()
    cite_sid = id_gen.next()
    cite_html = (
        f'<div class="se-module se-module-text se-cite">'
        f'<!-- SE-TEXT {{ --><p class="se-text-paragraph se-text-paragraph-align- " style="" id="{cite_pid}">'
        f'<span style="" class="se-fs- se-ff-   " id="{cite_sid}">{cite}</span>'
        f'</p><!-- }} SE-TEXT --></div>'
    )

    return f"""<div class="se-component se-quotation se-l-default" id="{cid}">
    <div class="se-component-content">
        <div class="se-section se-section-quotation se-l-default">
            <blockquote class="se-quotation-container">
                <div class="se-module se-module-text se-quote">{quote_html}</div>
                {cite_html}
            </blockquote>
        </div>
    </div>
</div>"""


def make_quote_underline(text, cfg, id_gen):
    """se-l-quotation_underline 소제목 인용블록"""
    cid = id_gen.next()
    pid = id_gen.next()
    sid = id_gen.next()

    qfi = cfg.get("quote_font_size_inline", "")
    # underline 소제목: 색상은 검정 (또는 omit_default_color/quote_underline_omit_color면 빈값)
    omit_color = cfg.get("omit_default_color", False) or cfg.get("quote_underline_omit_color", False)
    color_part = "" if omit_color else "color:#000000;"
    style_attr = f'{qfi}{color_part}'

    return f"""<div class="se-component se-quotation se-l-quotation_underline" id="{cid}">
    <div class="se-component-content">
        <div class="se-section se-section-quotation se-l-quotation_underline">
            <blockquote class="se-quotation-container">
                <div class="se-module se-module-text se-quote"><!-- SE-TEXT {{ --><p class="se-text-paragraph se-text-paragraph-align- " style="" id="{pid}"><span style="{style_attr}" class="{cfg['quote_fs_class']} {cfg['quote_ff_class']}" id="{sid}"><i><b>{text}</b></i></span></p><!-- }} SE-TEXT --></div>
            </blockquote>
        </div>
    </div>
</div>"""


def make_quote_line(text, cfg, id_gen):
    """se-l-quotation_line 부제목 인용블록 (리움)"""
    cid = id_gen.next()
    pid = id_gen.next()
    sid = id_gen.next()

    qfi = cfg.get("quote_font_size_inline", "")

    return f"""<div class="se-component se-quotation se-l-quotation_line" id="{cid}">
    <div class="se-component-content">
        <div class="se-section se-section-quotation se-l-quotation_line">
            <blockquote class="se-quotation-container">
                <div class="se-module se-module-text se-quote"><!-- SE-TEXT {{ --><p class="se-text-paragraph se-text-paragraph-align- " style="" id="{pid}"><span style="{qfi}" class="{cfg['quote_fs_class']} {cfg['quote_ff_class']}" id="{sid}">{text}</span></p><!-- }} SE-TEXT --></div>
            </blockquote>
        </div>
    </div>
</div>"""


def make_hr(cfg, id_gen):
    """구분선"""
    cid = id_gen.next()
    layout = cfg["hr_layout"]

    return f"""<div class="se-component se-horizontalLine {layout}" id="{cid}">
    <div class="se-component-content">
        <div class="se-section se-section-horizontalLine {layout} se-section-align-center">
            <div class="se-module se-module-horizontalLine">
                <hr class="se-hr">
            </div>
        </div>
    </div>
</div>"""


def make_related_posts(titles, cfg, id_gen, accent_color, highlight_color):
    """함께보면 좋은칼럼 섹션"""
    paragraphs = []

    # 제목
    paragraphs.append(make_paragraph(
        [{"style": "bold", "text": "[함께보면 좋은칼럼]"}],
        cfg, id_gen, accent_color, highlight_color, align="center"
    ))
    # 빈줄
    paragraphs.append(make_blank_line(cfg, id_gen, accent_color, highlight_color))
    # 관련 글 제목들
    for title in titles:
        paragraphs.append(make_paragraph(
            [{"style": "highlight_bold", "text": title}],
            cfg, id_gen, accent_color, highlight_color, align="center"
        ))

    return make_text_component(paragraphs, id_gen)


def make_cta_table(cfg, id_gen, accent_color):
    """CTA 테이블 (불광 전용)"""
    cid = id_gen.next()
    html = cfg["cta_table_html"]
    return html.format(id=cid, accent=accent_color)
