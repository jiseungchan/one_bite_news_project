"""
cardnews.py — 'AI 활용 카드뉴스' 파일 검사·색인 도구 (LLM 토큰 0)

카드뉴스 파일: web/cardnews/YYYY-MM-DD.json
{
  "date": "2026-11-30",
  "reviewed": "2026-11-30",            # 원문 대조 검토를 마친 날
  "cards": [
    {
      "kind": "후기" | "빠른소식",
      "source": "지피터스",              # 커뮤니티·매체 이름
      "title": "원문 제목",
      "url": "https://...",               # 실제로 열어 본 원문 주소
      "hook": "카드 앞면 한 줄 (30자 안팎)",
      "what": "무엇을 했나 (1~2문장)",
      "how": ["어떻게 1", "어떻게 2", "어떻게 3"],
      "result": "결과 — 수치는 원문 그대로",
      "tryit": "나도 해볼 점 (1문장)",
      "tools": ["Claude Code", "MCP"]
    }
  ]
}

사용법 (프로젝트 루트에서)
  python tools/cardnews.py check 2026-11-30   # 형식 + 원문 주소 검사. 문제 있으면 종료코드 1
  python tools/cardnews.py gate 2026-11-30    # 워크플로용: 원문이 잘못된 카드만 빼고 저장
  python tools/cardnews.py index              # web/cardnews.json 목록 다시 만들기
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_sources import BAD, check  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "web" / "cardnews"
INDEX = ROOT / "web" / "cardnews.json"
REQUIRED = ("kind", "source", "title", "url", "hook", "what", "how", "result", "tryit")


def load(day: str) -> dict:
    return json.loads((DIR / f"{day}.json").read_text(encoding="utf-8"))


def form_errors(card: dict) -> list[str]:
    errs = [f"'{k}' 없음" for k in REQUIRED if not card.get(k)]
    if card.get("kind") not in ("후기", "빠른소식"):
        errs.append("kind는 '후기' 또는 '빠른소식'")
    if not isinstance(card.get("how", []), list):
        errs.append("how는 목록")
    if len(card.get("hook", "")) > 45:
        errs.append("hook이 너무 김(45자 이하)")
    return errs


def verify(day: str):
    data = load(day)
    results = []
    for i, c in enumerate(data.get("cards", [])):
        probe = {"filename": f"{day}#{i + 1}", "title": c.get("title", ""), "sourceUrl": c.get("url", ""),
                 "description": " ".join([c.get("hook", ""), c.get("what", ""), c.get("result", "")])}
        r = check(probe)
        results.append((c, form_errors(c), r))
    return data, results


def cmd_check(day: str) -> int:
    data, results = verify(day)
    bad = 0
    for c, errs, r in results:
        flag = "OK " if not errs and r["status"] not in BAD else "NG "
        bad += flag == "NG "
        print(f"{flag}[{c.get('kind')}/{c.get('source')}] {c.get('title', '')[:40]} — 원문 {r['status']} {r.get('why', '')}"
              + (f" / 형식: {', '.join(errs)}" if errs else ""))
    kinds = [c.get("kind") for c, _, _ in results]
    print(f"카드 {len(results)}장 (후기 {kinds.count('후기')} · 빠른소식 {kinds.count('빠른소식')}), 문제 {bad}장"
          + ("" if data.get("reviewed") else " · reviewed 표시 없음"))
    return 1 if bad or not data.get("reviewed") else 0


def cmd_gate(day: str) -> int:
    data, results = verify(day)
    keep = [c for c, errs, r in results if r["status"] not in BAD and not errs]
    dropped = len(results) - len(keep)
    if keep:
        data["cards"] = keep
        (DIR / f"{day}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    else:
        (DIR / f"{day}.json").unlink()
    print(f"{day}: 카드 {len(keep)}장 발행, {dropped}장 제외(원문 주소 오류·형식 오류)")
    return 0


def cmd_index() -> int:
    days = []
    for f in sorted(DIR.glob("*.json"), reverse=True):
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        cards = d.get("cards", [])
        if cards:
            days.append({"date": f.stem, "count": len(cards), "hooks": [c.get("hook", "") for c in cards[:3]]})
    INDEX.write_text(json.dumps({"days": days}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"web/cardnews.json — {len(days)}일치")
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("check", "gate", "index"):
        print(__doc__)
        sys.exit(2)
    if sys.argv[1] == "index":
        sys.exit(cmd_index())
    rc = 0
    for day in sys.argv[2:]:
        rc |= (cmd_check if sys.argv[1] == "check" else cmd_gate)(day)
    sys.exit(rc)
