"""4개 블로그 스타일별 설정"""

# 불광 CTA 테이블 고정 HTML (색상 치환 대상: #ba0000)
BULGWANG_CTA_TABLE = """<div class="se-component se-table se-l-default" id="{id}">
    <div class="se-component-content">
        <div class="se-section se-section-table se-l-default se-section-align-center" style="width: 100.0%;">
            <div class="se-table-container">
                <table class="se-table-content" style="border-collapse:collapse;width:100%;">
                    <tbody><tr class="se-tr"><td class="se-cell" colspan="3" rowspan="1" style="width: 100.0%; height: 43.0px; background-color:#ffcdc0; border:1px solid #e0e0e0;">
                        <div class="se-module se-module-text"><p class="se-text-paragraph se-text-paragraph-align-center " style="text-align:center;"><span style="" class="se-fs- se-ff-nanummaruburi   "><b>환자 한 분 한분께 집중하기 위해,</b></span></p></div>
                        <div class="se-module se-module-text"><p class="se-text-paragraph se-text-paragraph-align-center " style="text-align:center;"><span style="" class="se-fs- se-ff-nanummaruburi   "><b>전문 상담은 예약제로</b></span></p></div>
                        <div class="se-module se-module-text"><p class="se-text-paragraph se-text-paragraph-align-center " style="text-align:center;"><span style="" class="se-fs- se-ff-nanummaruburi   "><b>진행하고 있습니다.</b></span></p></div>
                    </td></tr><tr class="se-tr"><td class="se-cell" colspan="3" rowspan="1" style="width: 100.0%; height: 43.0px; border:1px solid #e0e0e0;">
                        <div class="se-module se-module-text"><p class="se-text-paragraph se-text-paragraph-align-center " style="text-align:center;"><span style="color:{accent};" class="se-fs- se-ff-nanummaruburi   "><b>전화 문의  :  0507-1402-7512</b></span></p></div>
                    </td></tr><tr class="se-tr"><td class="se-cell" colspan="3" rowspan="1" style="width: 100.0%; height: 43.0px; border:1px solid #e0e0e0;">
                        <div class="se-module se-module-text"><p class="se-text-paragraph se-text-paragraph-align-center " style="text-align:center;"><span style="color:{accent};" class="se-fs- se-ff-nanummaruburi   "><b>네이버 예약 문의 :</b></span></p></div>
                        <div class="se-module se-module-text"><p class="se-text-paragraph se-text-paragraph-align-center " style="text-align:center;"><span style="color:#2196f3;" class="se-fs-fs13 se-ff-system   "><a href="https://buly.kr/7bINIQt" class="se-link" target="_blank"><u>https://buly.kr/7bINIQt</u></a></span></p></div>
                    </td></tr><tr class="se-tr"><td class="se-cell" colspan="3" rowspan="1" style="width: 100.0%; height: 43.0px; border:1px solid #e0e0e0;">
                        <div class="se-module se-module-text"><p class="se-text-paragraph se-text-paragraph-align-center " style="text-align:center;"><span style="color:{accent};" class="se-fs- se-ff-nanummaruburi   "><b>인스타 바로가기</b></span></p></div>
                        <div class="se-module se-module-text"><p class="se-text-paragraph se-text-paragraph-align-center " style="text-align:center;"><span style="color:{accent};" class="se-fs- se-ff-nanummaruburi   "><a href="https://buly.kr/8Iwxpor" class="se-link" target="_blank">불광고려마취통증의학과</a></span></p></div>
                    </td></tr></tbody>
                </table>
            </div>
        </div>
    </div>
</div>"""


STYLE_CONFIGS = {
    "bonecure": {
        "fs_class": "se-fs-fs16",
        "ff_class": "se-ff-nanummaruburi",
        "font_size_inline": "",  # 본큐어: 인라인 font-size 없음 (클래스만 사용)
        "line_height": "",
        "align_default": "center",
        "center_wrap": True,
        "omit_text_align_inline": True,  # 본큐어: style="" 만 (text-align 인라인 없음)
        "accent_color": "#ba0000",
        "highlight_color": "#fff8b2",
        "quote_fs_class": "se-fs-fs24",
        "quote_ff_class": "se-ff-   ",
        "quote_font_size_inline": "font-size:24px;",  # 네이버 에디터 paste 시 fs24 클래스 미적용 방지
        "quote_default_text_color": "#000000",  # 본큐어: 검정
        "quote_default_bold": True,
        "subtitle_quote_type": "default",
        "hr_layout": "se-l-default",
        "default_spacing": 2,
        "has_cta_table": False,
        "has_intro_notice": False,
        "has_divider_sandwich": False,
        "photo_center_wrap": True,  # 본큐어: 사진 <center> 래핑
        "omit_default_color": False,
        "cta_table_html": "",
    },
    "lium": {
        "fs_class": "se-fs-",
        "ff_class": "se-ff-",
        "font_size_inline": "font-size:15px;",
        "line_height": "line-height:2.1;",
        "align_default": "left",
        "center_wrap": False,
        "omit_text_align_inline": False,
        "accent_color": "#ba0000",
        "highlight_color": "#ffe3c8",
        "quote_fs_class": "se-fs-",
        "quote_ff_class": "se-ff-   ",
        "quote_font_size_inline": "font-size:15px;",
        "quote_default_text_color": "",  # 리움: 색상 없음
        "quote_default_bold": False,  # 리움: 인용블록 볼드 없음
        "subtitle_quote_type": "line",
        "hr_layout": "se-l-default",
        "default_spacing": 1,
        "has_cta_table": False,
        "has_intro_notice": False,
        "has_divider_sandwich": True,
        "photo_center_wrap": False,
        "omit_default_color": True,  # 리움: 본문 span에 color:#000000; 안 넣음
        "cta_table_html": "",
    },
    "sejong": {
        "fs_class": "se-fs-fs19",
        "ff_class": "se-ff-nanummaruburi",
        "font_size_inline": "font-size:19px;",
        "line_height": "",
        "align_default": "left",
        "center_wrap": False,
        "omit_text_align_inline": False,
        "accent_color": "#007433",
        "highlight_color": "#fff8b2",
        "quote_fs_class": "se-fs-fs24",
        "quote_ff_class": "se-ff-   ",
        "quote_font_size_inline": "font-size:24px;",  # 네이버 에디터 paste 시 fs24 클래스 미적용 방지
        "quote_default_text_color": "#000000",  # 세종바른: 검정
        "quote_default_bold": True,
        "subtitle_quote_type": "underline",
        "hr_layout": "se-l-line3",
        "default_spacing": 2,
        "has_cta_table": False,
        "has_intro_notice": False,
        "has_divider_sandwich": False,
        "photo_center_wrap": False,
        "omit_default_color": False,
        "cta_table_html": "",
    },
    "bulgwang": {
        "fs_class": "se-fs-fs19",
        "ff_class": "se-ff-nanummaruburi",
        "font_size_inline": "font-size:19px;",
        "line_height": "line-height:2.1;",
        "align_default": "left",
        "center_wrap": False,
        "omit_text_align_inline": False,
        "accent_color": "#ba0000",
        "highlight_color": "#fff8b2",
        "quote_fs_class": "se-fs-fs24",
        "quote_ff_class": "se-ff-   ",
        "quote_font_size_inline": "font-size:24px;",  # 네이버 에디터 paste 시 fs24 클래스 미적용 방지
        "quote_default_text_color": "accent",  # 불광: 강조색
        "quote_default_bold": True,
        "quote_underline_omit_color": True,  # 불광: underline span style="" 빈값
        "subtitle_quote_type": "underline",
        "hr_layout": "se-l-line3",
        "default_spacing": 2,
        "has_cta_table": True,
        "has_intro_notice": True,
        "has_divider_sandwich": False,
        "photo_center_wrap": False,
        "omit_default_color": False,
        "cta_table_html": BULGWANG_CTA_TABLE,
    },
}
