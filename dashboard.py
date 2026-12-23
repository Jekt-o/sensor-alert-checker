import csv
from html import escape
from pathlib import Path
from statistics import mean

THRESHOLD = 58
CHART_BASE = 45
TITLE = "우리 공장 온도 관제판"


def main():
    log_path = Path(__file__).with_name("sensor_log.csv")
    with log_path.open(newline="", encoding="utf-8-sig") as file:
        records = [(row["시간"], float(row["온도"])) for row in csv.DictReader(file)]

    print(TITLE)
    average_text = peak_text = "기록 없음"
    print(f"기록 수: {len(records)}건")
    if records:
        average = mean(temp for _, temp in records)
        time, highest = max(records, key=lambda record: record[1])
        average_text = f"{average:.1f}도"
        peak_text = f"{highest}도 ({time})"
    print(f"평균 온도: {average_text}")
    print(f"최고 온도: {peak_text}")

    exceeded = sum(temp > THRESHOLD for _, temp in records)
    print(f"{THRESHOLD}도 초과 횟수: {exceeded}회")

    records.sort(key=lambda record: record[0])
    for time, temp in records:
        bar = "■" * max(0, int(temp - 45))
        alert = " 경보" if temp > THRESHOLD else ""
        print(f"{time} {temp}도 {bar}{alert}".rstrip())

    report = render_report(records, average_text, peak_text, exceeded)
    log_path.with_name("report.html").write_text(report, encoding="utf-8")


STYLE = """
* { box-sizing: border-box }
body { margin: 0; background: #f2f6fc; color: #142d51;
       font: 15px/1.5 system-ui, sans-serif; font-variant-numeric: tabular-nums }
main { max-width: 960px; margin: auto; padding: 32px 16px }
h1 { margin: 0 0 22px; font-size: clamp(23px, 4vw, 32px); color: #1244a2 }
h2 { margin: 0; font-size: 19px }
.cards { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px }
article, section { border: 1px solid #dae4f3; background: white; border-radius: 16px;
                   padding: 20px; box-shadow: 0 4px 14px #143e7806 }
article { color: #506483 }
strong { display: block; margin-top: 6px; font-size: 21px; color: #174aba }
article:first-child, article:first-child strong { background: #174aba; color: white }
section { margin-top: 18px }
header { display: flex; flex-wrap: wrap; align-items: center; gap: 12px;
         justify-content: space-between; margin-bottom: 16px }
small { color: #536684 }
.chart { overflow-x: auto; font-size: 13px }
.plot { position: relative; display: flex; align-items: end; height: 220px;
        margin: 28px 0 54px 44px; box-shadow: 0 1px #9eafc6 }
.column { flex: 1; position: relative; height: 100%; text-align: center }
.bar { position: absolute; bottom: 0; left: 20%; width: 60%;
       background: #2866da; border-radius: 5px 5px 0 0 }
.column b { position: absolute; top: calc(100% + 6px); left: 0; width: 100% }
.column small { display: block; font-size: 12px }
.limit { position: absolute; width: 100%; border-top: 2px dashed #971933;
         transform: translateY(1px); box-shadow: 0 1px white }
.limit b, .base { position: absolute; right: calc(100% + 6px); white-space: nowrap;
                  bottom: 0; transform: translateY(50%) }
td:last-child, th:last-child { text-align: right }
.alert { color: #b72137 }
.alert .bar { background: #dc3449 }
table { width: 100%; border-collapse: collapse; margin-top: 14px; text-align: left }
td, th { padding: 10px; border-bottom: 1px solid #e8eef7 }
th { background: #f3f7fd; color: #435c80 }
span { background: #eaf2ff; color: #154eae; border-radius: 20px;
       padding: 3px 10px; font-size: 13px; font-weight: 600 }
.alert span { background: #ffebee; color: inherit }
@media (max-width: 800px) {
    .cards { grid-template-columns: repeat(2, 1fr) }
    article, section { padding: 14px }
    strong { font-size: 17px }
}
"""


def render_report(records, average, peak, exceeded):
    bars, rows = [], []
    top = max(THRESHOLD, max((temp for _, temp in records), default=THRESHOLD))
    scale = 100 / (top - CHART_BASE)
    limit = (THRESHOLD - CHART_BASE) * scale
    for time, temp in records:
        time = escape(time)
        alarm = temp > THRESHOLD
        css = "alert" if alarm else ""
        status = "경보" if alarm else "정상"
        height = max(0, temp - CHART_BASE) * scale
        bars.append(
            f'<div class="column {css}">'
            f'<div class="bar" style="height:{height}%"></div>'
            f'<b>{temp}도<small>{time}</small></b></div>'
        )
        rows.append(
            f'<tr class="{css}"><td>{time}</td><td>{temp}도</td>'
            f'<td><span>{status}</span></td></tr>'
        )

    chart = f"""
    <div class="chart">
      <div class="plot" style="min-width:{len(records) * 60}px">
        <b class="base">{CHART_BASE}도</b>
        {''.join(bars)}
        <div class="limit alert" style="bottom:{limit}%"><b>{THRESHOLD}도</b></div>
      </div>
    </div>"""
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{TITLE}</title>
<style>{STYLE}</style>
</head>
<body>
<main>
<h1>{TITLE}</h1>
<div class="cards">
  <article>기록 수<strong>{len(records)}건</strong></article>
  <article>평균 온도<strong>{average}</strong></article>
  <article>최고 온도<strong>{escape(peak)}</strong></article>
  <article>경보 수<strong class="alert">{exceeded}회</strong></article>
</div>
<section>
  <header><h2>시간별 온도</h2><small>정상 · <b class="alert">경보 ({THRESHOLD}도 초과)</b></small></header>
  {chart if records else '기록 없음'}
</section>
<section>
  <h2>전체 기록</h2>
  <table>
    <thead><tr><th>시간</th><th>온도</th><th>상태</th></tr></thead>
    <tbody>{''.join(rows) or '<tr><td colspan="3">기록 없음</td></tr>'}</tbody>
  </table>
</section>
</main>
</body>
</html>
"""


if __name__ == "__main__":
    main()
