import json
import os
from datetime import datetime, timezone, timedelta

KST = timezone(timedelta(hours=9))
DATA_PATH = "data/yaksul_data.json"


def prune_old_records(obj, cutoff_year):
    """현재 연도 기준 2년 초과(cutoff_year 미만) 과거 연도 데이터 정리"""
    if isinstance(obj, list):
        pruned = []
        for item in obj:
            if isinstance(item, dict):
                year = item.get("year") or item.get("academicYear")
                if isinstance(year, int) and year < cutoff_year:
                    continue
                date_str = item.get("date") or item.get("examDate")
                if isinstance(date_str, str) and len(date_str) >= 4 and date_str[:4].isdigit():
                    if int(date_str[:4]) < cutoff_year:
                        continue
            pruned.append(prune_old_records(item, cutoff_year))
        return pruned
    if isinstance(obj, dict):
        return {k: prune_old_records(v, cutoff_year) for k, v in obj.items()}
    return obj


def main():
    if not os.path.exists(DATA_PATH):
        print(f"{DATA_PATH} 파일이 없습니다. 먼저 JSON 데이터를 채워 주세요.")
        return

    with open(DATA_PATH, "r", encoding="utf-8") as f:
        content = f.read().strip()
        if not content:
            print(f"{DATA_PATH} 파일이 비어 있어 동기화를 건너뜁니다.")
            return
        data = json.loads(content)

    now_kst = datetime.now(KST)
    cutoff_year = now_kst.year - 2

    if isinstance(data, dict):
        data = prune_old_records(data, cutoff_year)
        data["lastUpdated"] = now_kst.strftime("%Y-%m-%d %H:%M:%S KST")
    elif isinstance(data, list):
        data = prune_old_records(data, cutoff_year)

    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"동기화 완료: {now_kst.strftime('%Y-%m-%d %H:%M:%S KST')} (보존 기준: {cutoff_year}년 이후)")


if __name__ == "__main__":
    main()
