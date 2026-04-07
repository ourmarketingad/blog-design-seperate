"""Flask API 라우트 — 디자인(HTML 변환) 전용"""
import os
import json
import re
import anthropic
from flask import Blueprint, request, jsonify, session
import config

api_bp = Blueprint("api", __name__, url_prefix="/api")


# ===== 인증 =====
@api_bp.route("/login", methods=["POST"])
def login():
    data = request.json
    if data.get("password") == config.ADMIN_PASSWORD:
        session["authenticated"] = True
        return jsonify({"success": True})
    return jsonify({"success": False, "error": "비밀번호가 틀립니다."}), 401


@api_bp.route("/logout", methods=["POST"])
def logout():
    session.pop("authenticated", None)
    return jsonify({"success": True})


# ===== HTML 디자인 변환 =====
STYLE_MAP = {
    "bonecure": "HTML변환_지침_본큐어익명버전.xml",
    "lium": "HTML변환_지침_리움버전.xml",
    "sejong": "HTML변환_지침_세종바른버전.xml",
    "bulgwang": "HTML변환_지침_불광버전.xml",
}


@api_bp.route("/color-presets", methods=["GET"])
def get_color_presets():
    """색상 프리셋 목록 반환"""
    preset_path = os.path.join(config.COMMON_DIR, "color_presets.json")
    with open(preset_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return jsonify(data["presets"])


# 각 스타일별 원래 색상 (치환 시 이 색상을 찾아서 바꿈)
STYLE_COLORS = {
    "bonecure": {"accent": "#ba0000", "highlight": "#fff8b2"},
    "lium": {"accent": "#ba0000", "highlight": "#ffe3c8"},
    "sejong": {"accent": "#007433", "highlight": "#fff8b2"},
    "bulgwang": {"accent": "#ba0000", "highlight": "#fff8b2"},
}


@api_bp.route("/convert-html", methods=["POST"])
def convert_html():
    """블로그 텍스트를 선택한 스타일의 HTML로 변환 (2단계: Claude JSON 분석 + Python 조립)"""
    from assembler.claude_json_prompt import get_system_prompt
    from assembler.html_assembler import assemble_html

    data = request.json
    style = data.get("style", "")
    text = data.get("text", "").strip()
    accent_color = data.get("accent_color", "")
    highlight_color = data.get("highlight_color", "")

    if not text:
        return jsonify({"error": "텍스트를 입력해주세요."}), 400

    if style not in STYLE_MAP:
        return jsonify({"error": f"지원하지 않는 스타일: {style}"}), 400

    if not config.CLAUDE_API_KEY:
        return jsonify({"error": "Claude API 키를 설정해주세요. (.env 파일)"}), 400

    try:
        client = anthropic.Anthropic(api_key=config.CLAUDE_API_KEY)
        system_prompt = get_system_prompt(style)

        content = ""
        input_tokens = 0
        output_tokens = 0
        with client.messages.stream(
            model=config.CLAUDE_MODEL,
            max_tokens=8192,
            system=system_prompt,
            messages=[{"role": "user", "content": text}],
        ) as stream:
            for text_chunk in stream.text_stream:
                content += text_chunk
            final_message = stream.get_final_message()
            input_tokens = final_message.usage.input_tokens
            output_tokens = final_message.usage.output_tokens

        content = content.strip()
        if content.startswith("```json"):
            content = content[7:]
        if content.startswith("```"):
            content = content[3:]
        if content.endswith("```"):
            content = content[:-3]
        content = content.strip()

        content = re.sub(r',\s*([}\]])', r'\1', content)

        try:
            json_data = json.loads(content)
        except json.JSONDecodeError:
            content = re.sub(r'(?<=": ")(.*?)(?="[,\s}])', lambda m: m.group(0).replace('\n', '\\n'), content, flags=re.DOTALL)
            json_data = json.loads(content)

        html = assemble_html(json_data, style, accent_color, highlight_color)

        return jsonify({
            "html": html,
            "usage": {
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
            },
        })
    except json.JSONDecodeError as e:
        return jsonify({"error": f"Claude JSON 파싱 실패: {str(e)}. 다시 시도해주세요."}), 500
    except Exception as e:
        return jsonify({"error": f"API 호출 실패: {str(e)}"}), 500
