import csv
from pathlib import Path
from statistics import mean

THRESHOLD = 58


def main():
    log_path = Path(__file__).with_name("sensor_log.csv")
    with log_path.open(newline="", encoding="utf-8-sig") as file:
        records = [(row["시간"], float(row["온도"])) for row in csv.DictReader(file)]

    print("우리 공장 온도 관제판")
    print(f"기록 수: {len(records)}건")
    if records:
        average = mean(temp for _, temp in records)
        time, highest = max(records, key=lambda record: record[1])
        print(f"평균 온도: {average:.1f}도")
        print(f"최고 온도: {highest}도 ({time})")
    else:
        print("평균 온도: 기록 없음")
        print("최고 온도: 기록 없음")

    exceeded = sum(temp > THRESHOLD for _, temp in records)
    print(f"{THRESHOLD}도 초과 횟수: {exceeded}회")

    for time, temp in sorted(records, key=lambda record: record[0]):
        bar = "■" * max(0, int(temp - 45))
        alert = " 경보" if temp > THRESHOLD else ""
        print(f"{time} {temp}도 {bar}{alert}".rstrip())


if __name__ == "__main__":
    main()
