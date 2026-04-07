"""SE-ID 생성기 — UUID 형식"""
import uuid


class IdGenerator:
    def next(self):
        """SE-{UUID} 형식의 ID 반환 (네이버 스마트에디터 호환)"""
        return f"SE-{uuid.uuid4()}"
