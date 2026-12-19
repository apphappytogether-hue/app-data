"""6단계(시험): 한국어문회 첫 화면에서 시험 일정을 읽어 JSON으로 저장한다.

- 읽는 곳: https://www.hanja.re.kr/ 한 페이지만, 한 번 실행에 요청 1회
- 정기시험: "YYYY년 전국한자능력검정시험 전체 일정" 표
- 수시시험: "제N회 수시 전국한자능력검정시험" 카드(접수기간·시험일시·합격발표)
- 다음 해 일정이 그림(팝업)으로만 올라와 있으면 글자로는 못 읽음 → popup_image 주소만 남김
결과: 결과/exam_schedule.json
실행: python3 -I 스크립트/6_시험일정.py [--html 저장된.html] [--out 저장경로] [--manual 수동.json]
      (--html을 주면 인터넷 대신 그 파일을 읽음. 수동 파일은 그림으로만 공지된 회차를 옮겨 적은 것)
"""
import json, re, sys, urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
URL = "https://www.hanja.re.kr/"


def text_of(html):
    t = re.sub(r"<script.*?</script>|<style.*?</style>|<!--.*?-->", " ", html, flags=re.S)
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", t)


def parse(html):
    t = text_of(html)
    out = {"source": URL, "regular": [], "occasional": [], "popup_images": []}
    m = re.search(r"(\d{4})년 전국한자능력검정시험 전체 일정(.*?)원서 접수는", t)
    if m:
        year = int(m.group(1))
        out["regular_year"] = year
        for r in re.finditer(r"제(\d+)회 (\d\d)\.(\d\d) ~ (\d\d)\.(\d\d) (\d\d)\.(\d\d) (\d\d)\.(\d\d)", m.group(2)):
            n, a1, a2, b1, b2, e1, e2, p1, p2 = r.groups()
            d = lambda mm, dd: f"{year + (1 if int(mm) < int(a1) else 0)}-{mm}-{dd}"  # 해가 넘어가는 발표일 대비
            out["regular"].append({"round": int(n), "apply_from": d(a1, a2), "apply_to": d(b1, b2),
                                   "exam": d(e1, e2), "result": d(p1, p2)})
    seen = set()
    for r in re.finditer(r"제(\d+)회 수시 전국한자능력검정시험 접수기간 : (\d{4}\.\d\d\.\d\d) ~ (\d{4}\.\d\d\.\d\d).*?"
                         r"시험일시 : (\d{4}\.\d\d\.\d\d) / 시간 : (\d\d:\d\d)?.*?합격발표 : (\d{4}\.\d\d\.\d\d)", t):
        n, a, b, e, tm, p = r.groups()
        key = (n, e, tm)
        if key in seen:
            continue
        seen.add(key)
        f = lambda s: s.replace(".", "-")
        out["occasional"].append({"round": int(n), "apply_from": f(a), "apply_to": f(b), "exam": f(e),
                                  "time": tm, "result": f(p)})
    for img in re.findall(r'<img[^>]+src="([^"]+COM_POPUP[^"]+)"[^>]*alt="팝업 이미지"', html):
        out["popup_images"].append(img)
    return out


def merge_manual(data, manual):
    """수동 파일(그림 공지를 사람이 옮겨 적은 것)에서 자동으로 못 읽은 회차만 더한다."""
    for kind in ("regular", "occasional"):
        have = {(r["round"], r.get("time")) for r in data[kind]}
        for r in manual.get(kind, []):
            if (r["round"], r.get("time")) not in have:
                data[kind].append(dict(r, manual=True))
        data[kind].sort(key=lambda r: (r["exam"], r.get("time") or ""))


def main():
    """사용법: 6_시험일정.py [--html 저장된.html] [--out 저장경로] [--manual 수동.json]"""
    args = sys.argv[1:]
    opt = lambda k: args[args.index(k) + 1] if k in args else None
    html_path = opt("--html") or (args[0] if args and not args[0].startswith("--") else None)
    out = Path(opt("--out") or ROOT / "결과/exam_schedule.json")
    manual_path = opt("--manual")
    if html_path:
        html = open(html_path, encoding="utf-8", errors="ignore").read()
    else:
        req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (schedule check, once a day)"})
        html = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "ignore")
    data = parse(html)
    ok = bool(data["regular"]) or bool(data["occasional"])
    if manual_path and Path(manual_path).exists():
        merge_manual(data, json.load(open(manual_path, encoding="utf-8")))
    data["fetched_at"] = datetime.now(timezone(timedelta(hours=9))).isoformat(timespec="minutes")
    data["ok"] = ok
    print(json.dumps(data, ensure_ascii=False, indent=1))
    if not ok:
        # 사이트 모양이 바뀌어 못 읽음 → 이전 파일을 그대로 두고 실패로 알림(GitHub이 메일 보냄)
        return 1
    out.parent.mkdir(parents=True, exist_ok=True)
    json.dump(data, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
