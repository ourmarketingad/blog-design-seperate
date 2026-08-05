# PROJECT_STATUS — blog-design-seperate

> 마지막 갱신: 2026-08-05

## 한 줄 설명
blog-design에서 **HTML 변환 기능만 분리한 경량 Flask 앱** (원고 생성·병원 데이터 없음).

## 현재 상태
- 사용 가능. `python app.py` → localhost:5001
- **변환 규칙은 3개 변환기 중 가장 정교**: 한국어 조사 공백 복원, 쉼표 나열 강조 규칙, 체크리스트 ✓ 규칙, 인용블록 font-size 인라인

## 다음 작업
- [ ] (합치기 검토) SE 변환기 3중 중복 — 이 저장소를 표준으로 삼고 blog-se의 병원 색 3곳(룬·새라·다시봄날)만 흡수하면 단일화 가능

## 참고
- 2단계 변환 방식: Claude가 JSON 출력 → Python이 HTML 조립 (결정적 출력)
- color_presets.json에 색 조합 4종
