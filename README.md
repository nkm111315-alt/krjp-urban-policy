# 한일 도시정책 연구소

서울×도쿄, 부산×오사카의 부동산 시장과 도시·건축·부동산 정책을 비교하는 정적 사이트입니다. 정보팀(Claude 예약 작업)이 매일 밤 9시에 그날 소식을 조사해 다음 날 판으로 `data/` 아래 파일을 갱신하면 GitHub Pages가 사이트를 다시 게시합니다.

## 파일 구조
- `index.html`: 사이트 전체. `data/`의 JSON을 읽어 그립니다. 파일이 없으면 페이지 안의 기본값을 씁니다.
- `data/content.json`: 섹션 내용 현재판 (형식은 아래).
  - `updated`: 섹션별 마지막 갱신일 `{overview, mapband, seoul-tokyo, busan-osaka, factors, politics, past, future, bills}` → `YYYY-MM-DD`. 사이트가 섹션 제목 옆 갱신일과 첫 화면 "최근 업데이트" 줄에 씁니다.
- `data/archive/index.json`: 자료실 목록 `[{date, label, changes:[...], file}]`, 최신이 앞.
- `data/archive/<YYYY-MM-DD>.json`: 보관된 판. `content.json`과 같은 형식. 7일이 지나면 `tools/prune_archive.py`가 지웁니다(가장 최근 보관본 하나는 남김).
- `data/bills.json`: 법안·조례 트래커 `[{id, country:"KR"|"JP", scope, title, summary, stage:0~4, impact, updated, logged(사이트에 마지막으로 반영한 날), source}]`.
- `data/briefs/index.json`: 브리핑 날짜 목록 `["YYYY-MM-DD", ...]`.
- `data/briefs/<YYYY-MM-DD>.json`: 그날 브리핑 `{date, lead, realestate:[item], politics:[item], policy:[item], kpi_flags:[]}`, item = `{pair, city, country, headline, detail, date, source}`.
- `data/status.json`: `{asof:"YYYY년 M월 D일", note}`.
- `briefings/<분야>/YYYY-MM-DD_<분야>.md`: 정보팀 원문 브리핑.

## content.json 형식
```
{ asof, label,
  hero:{h1:["첫 줄","둘째 줄"], lede},
  rates:{kr:["3.25%","설명"], jp:["1.25%","설명"]},
  map:{seoul:["수치","설명"], busan:[...], osaka:[...], tokyo:[...]},
  pairs:{st:{title, verdict}, bo:{title, verdict}},
  city:{seoul|tokyo|busan|osaka:{stats:[["지표","수치","설명"]], proj:[["on|plan|fight|done","사업"]], pol:[["on|plan|fight|done","정책"]], lead}},
  titles:{factors, politics, past, future},
  factors:[["변수","한국","up|down|mix","일본","up|down|mix"]],
  who:[["kr|jp","도시","이름","관계","설명",[당선%,"kr|jp",차점%,"kr|jp"] 또는 null,"득표 설명"]],
  past:[["항목","도쿄 1989~1991","서울 2025~2026","판단"]], past2:[["항목","오사카","부산","판단"]],
  forecast:[["kr|jp","도시",[["기본",확률,"설명"],["상방",확률,"설명"],["하방",확률,"설명"]]]],
  calendar:[["시기","KR|JP","일정"]] }
```
모든 값은 평범한 글자입니다(HTML 금지).

## 검사
- `python3 tools/check.py`: 정보팀이 저장 전에 실행하는 검사(JSON, 뒤늦게 확인 표시, 예측 확률 합, 날짜 형식).

## 작업 규칙
- 기기 간 공유와 화면 수정 규칙은 `CLAUDE.md`에 있습니다.
- 웹에서 한 작업도 main에 반영합니다.
