"""
collect_community.py — AI 활용 후기·빠른소식 후보 글 목록 수집 (LLM 토큰 0, 표준 라이브러리만)

데일리 카드뉴스 예약 작업이 이 목록에서 글을 골라 원문을 열어 보고 카드를 만든다.
결과: _pipeline/cardnews-pool.md (사람·AI가 읽는 표) + _pipeline/cardnews-pool.json

  python tools/collect_community.py          # 최근 3일 글
  python tools/collect_community.py --days 7

소스
  후기     지피터스(GPTers) · 긱뉴스(GeekNews) · 요즘IT · AI4PKM(lifidea)
  빠른소식 AI 일잘러 뉴스레터(maily) · 클리앙 사용기 게시판 · 디시 '특이점이 온다' 개념글
  (스레드 choi.openai 는 로그인 없이 글이 보이지 않아 여기서는 수집하지 않는다)
"""
from __future__ import annotations

import html
import json
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_pipeline"
KST = timezone(timedelta(hours=9))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"

# 글 제목에 이 중 하나는 들어 있어야 AI 활용 글로 본다 (지피터스·AI4PKM·AI 일잘러는 전부 AI 글이라 생략)
AI_WORDS = ("AI", "에이전트", "agent", "클로드", "Claude", "GPT", "제미나이", "Gemini", "LLM", "코덱스", "Codex",
            "MCP", "스킬", "자동화", "프롬프트", "RAG", "옵시디언", "Obsidian", "노트북LM", "NotebookLM", "바이브",
            "커서", "Cursor", "PKM", "세컨드 브레인", "위키", "AX", "GLM", "딥시크", "퍼플렉시티", "코파일럿")


def safe_url(url: str) -> str:
    """한글이 든 주소(지피터스 등)를 요청 가능한 형태로 바꾼다."""
    return urllib.parse.quote(url, safe=":/?&=#%+~@!$,;'()*[]")


def get(url: str, timeout: int = 15) -> str:
    req = urllib.request.Request(safe_url(url), headers={"User-Agent": UA, "Accept-Language": "ko,en;q=0.8"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", errors="ignore")


def clean(s: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def parse_date(s: str):
    if not s:
        return None
    try:
        return parsedate_to_datetime(s).astimezone(KST)
    except Exception:
        pass
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(KST)
    except Exception:
        return None


def rss(url: str):
    root = ET.fromstring(get(url))
    ns = {"a": "http://www.w3.org/2005/Atom"}
    out = []
    for it in root.iter("item"):
        out.append((clean(it.findtext("title")), (it.findtext("link") or "").strip(),
                    parse_date(it.findtext("pubDate")), clean(it.findtext("description"))[:160]))
    for it in root.findall("a:entry", ns):
        link = it.find("a:link", ns)
        out.append((clean(it.findtext("a:title", namespaces=ns)), link.get("href") if link is not None else "",
                    parse_date(it.findtext("a:updated", namespaces=ns) or it.findtext("a:published", namespaces=ns)),
                    clean(it.findtext("a:content", namespaces=ns) or it.findtext("a:summary", namespaces=ns))[:160]))
    return out


def gpters():
    t = get("https://www.gpters.org/")
    out, seen = [], set()
    for m in re.finditer(r'href="(/[a-z0-9\-]+/post/[^"]+)"[^>]*>(.*?)</a>', t, re.S):
        href = m.group(1)
        if href in seen:
            continue
        seen.add(href)
        # 목록 카드의 글자에는 분류명·요약이 섞여 있어 주소의 제목 부분(slug)을 쓴다
        slug = urllib.parse.unquote(href.rsplit("/", 1)[-1])
        title = re.sub(r"-[a-z0-9]{6,}$", "", slug).replace("-", " ").strip() or clean(m.group(2))
        out.append((title[:120], "https://www.gpters.org" + href, None, clean(m.group(2))[:160]))
    return out


def maily():
    t = get("https://maily.so/goodjob")
    out, seen = [], set()
    for m in re.finditer(r'href="(https://maily\.so/goodjob/posts/[a-z0-9]+)[^"]*"[^>]*>(.*?)</a>', t, re.S):
        if m.group(1) in seen:
            continue
        seen.add(m.group(1))
        out.append((clean(m.group(2)).replace("AI 일잘러", "", 1).strip()[:120], m.group(1), None, ""))
    return out


def clien():
    t = get("https://www.clien.net/service/board/use")
    out, seen = [], set()
    for m in re.finditer(r'href="(/service/board/use/(\d+))[^"]*"[^>]*>(?:(?!</a>).)*?'
                         r'class="subject_fixed"[^>]*title="([^"]+)"', t, re.S):
        if m.group(2) in seen:
            continue
        seen.add(m.group(2))
        out.append((clean(m.group(3)), "https://www.clien.net" + m.group(1), None, ""))
    return out


def dcinside():
    t = get("https://gall.dcinside.com/mgallery/board/lists/?id=thesingularity&exception_mode=recommend")
    out, seen = [], set()
    for m in re.finditer(r'<td class="gall_tit[^"]*"[^>]*>\s*<a[^>]+href="(/mgallery/board/view/\?id=thesingularity&(?:amp;)?no=(\d+))'
                         r'[^"]*"[^>]*>(.*?)</a>', t, re.S):
        if m.group(2) in seen:
            continue
        seen.add(m.group(2))
        out.append((clean(m.group(3)), "https://gall.dcinside.com" + html.unescape(m.group(1)), None, ""))
    return out


SOURCES = [  # (이름, 구분, 수집 함수, AI 글만 거를지)
    ("지피터스", "후기", gpters, False),
    ("긱뉴스", "후기", lambda: rss("https://news.hada.io/rss/news"), True),
    ("요즘IT", "후기", lambda: rss("https://yozm.wishket.com/magazine/feed/"), True),
    ("AI4PKM", "후기", lambda: rss("https://lifidea.substack.com/feed"), False),
    ("AI 일잘러", "빠른소식", maily, False),
    ("클리앙 사용기", "빠른소식", clien, True),
    ("디시 특이점", "빠른소식", dcinside, True),
]


def is_ai(title: str) -> bool:
    low = title.lower()
    return any(w.lower() in low for w in AI_WORDS)


def collect(days: int):
    since = datetime.now(KST) - timedelta(days=days)
    rows, errors = [], []

    def run(src):
        name, kind, fn, filt = src
        try:
            items = fn()
        except Exception as e:
            return name, [], f"{type(e).__name__}: {e}"[:160]
        keep = []
        for title, url, dt, summary in items:
            if not title or not url:
                continue
            if dt and dt < since:
                continue
            if filt and not is_ai(title):
                continue
            keep.append({"source": name, "kind": kind, "title": title, "url": url,
                         "date": dt.strftime("%Y-%m-%d") if dt else "", "summary": summary})
        return name, keep[:15], None

    with ThreadPoolExecutor(max_workers=7) as ex:
        for name, keep, err in ex.map(run, SOURCES):
            rows += keep
            if err:
                errors.append({"source": name, "error": err})
    return rows, errors


def main():
    days = int(sys.argv[sys.argv.index("--days") + 1]) if "--days" in sys.argv else 3
    rows, errors = collect(days)
    OUT.mkdir(exist_ok=True)
    now = datetime.now(KST).strftime("%Y-%m-%d %H:%M")
    (OUT / "cardnews-pool.json").write_text(
        json.dumps({"collected_kst": now, "items": rows, "errors": errors}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    lines = [f"# 카드뉴스 후보 글 (수집 {now} KST, 최근 {days}일)", "",
             "| 구분 | 소스 | 날짜 | 제목 | 주소 |", "|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['kind']} | {r['source']} | {r['date'] or '-'} | {r['title'].replace('|', '/')} | {r['url']} |")
    if errors:
        lines += ["", "## 수집 실패", *[f"- {e['source']}: {e['error']}" for e in errors]]
    (OUT / "cardnews-pool.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    counts = {}
    for r in rows:
        counts[r["source"]] = counts.get(r["source"], 0) + 1
    print(f"후보 {len(rows)}건:", ", ".join(f"{k} {v}" for k, v in counts.items()),
          "| 실패:", ", ".join(e["source"] for e in errors) or "없음")


if __name__ == "__main__":
    main()
