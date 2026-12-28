import json
import os
import urllib.request
import urllib.error
from datetime import datetime, timezone, timedelta

KST = timezone(timedelta(hours=9))
DATA_PATH = "data/yaksul_data.json"


def check_url_status(url, timeout=10):
    """대학 입학처 URL 접속 가능 여부 확인"""
    if not url:
        return "no_url"
    try:
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0 (compatible; YaksulTrackerBot/1.0)"}
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return f"ok ({resp.status})"
    except urllib.error.HTTPError as e:
        return f"http_error ({e.code})"
    except Exception as e:
        return f"error ({type(e).__name__})"


def main():
    if not os.path.exists(DATA_PATH):
        print(f"{DATA_PATH} 파일이 없습니다.")
        return

    with open(DATA_PATH, "r", encoding="utf-8") as f:
        content = f.read().strip()
        if not content:
            print(f"{DATA_PATH} 파일이 비어 있습니다.")
            return
        data = json.loads(content)

    now_kst = datetime.now(KST)
    min_keep_year = now_kst.year - 2  # 현재 연도 기준 2년 전까지 보존

    # 1. 동기화 날짜 갱신 (사이트 형식: YYYY.MM.DD)
    data["lastSynced"] = now_kst.strftime("%Y.%m.%d")

    # 2. 대학별 2년 초과 연도 정리 및 입학처 링크 상태 점검
    universities = data.get("universities", [])
    for univ in universities:
        if isinstance(univ.get("years"), list):
            univ["years"] = [
                y for y in univ["years"]
                if not str(y).isdigit() or int(y) >= min_keep_year
            ]

        # 링크 유효성 점검 (로그 출력용, 기존 JSON 구조는 건드리지 않음)
        url = univ.get("url")
        status = check_url_status(url)
        print(f"[{univ.get('shortName', univ.get('id'))}] 링크 상태: {status}")

    # 3. 공지사항 배열이 있다면 2년 초과 항목 정리
    if isinstance(data.get("notices"), list):
        kept_notices = []
        for notice in data["notices"]:
            date_str = str(notice.get("date", ""))
            if len(date_str) >= 4 and date_str[:4].isdigit():
                if int(date_str[:4]) < min_keep_year:
                    continue
            kept_notices.append(notice)
        data["notices"] = kept_notices

    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"동기화 완료: {data['lastSynced']} (보존 기준: {min_keep_year}학년도 이후)")


if __name__ == "__main__":
    main()
