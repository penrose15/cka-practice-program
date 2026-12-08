import json
import click
from .config import WRONG_ANSWERS_DIR, SESSIONS_DIR, CKA_DOMAINS
from .practice import _print_question


def start_review():
    if not WRONG_ANSWERS_DIR.exists() or not list(WRONG_ANSWERS_DIR.glob("*.json")):
        print("오답노트가 비어 있습니다. 문제를 풀고 틀려봐야 쌓입니다!")
        return

    files = sorted(WRONG_ANSWERS_DIR.glob("*.json"))
    questions = []
    for f in files:
        try:
            questions.append((f, json.loads(f.read_text())))
        except Exception:
            pass

    print(f"\n=== 오답노트: {len(questions)}문제 ===\n")

    # 도메인별 분류 출력
    by_domain = {}
    for f, q in questions:
        d = q.get("domain", "unknown")
        by_domain.setdefault(d, []).append((f, q))

    for domain, items in by_domain.items():
        print(f"  {domain:<14} {len(items)}문제")

    print()
    choice = click.prompt(
        "어떻게 풀까요?",
        type=click.Choice(["all", "domain"]),
        default="all"
    )

    if choice == "domain":
        domain = click.prompt("도메인", type=click.Choice(list(by_domain.keys())))
        to_review = by_domain[domain]
    else:
        to_review = questions

    # 선택한 문제들을 연습 세션으로 순서대로 등록
    SESSIONS_DIR.mkdir(parents=True, exist_ok=True)
    session = {
        "mode": "review",
        "questions": [q for _, q in to_review],
        "files": [str(f) for f, _ in to_review],
        "current_index": 0,
    }
    session_file = SESSIONS_DIR / "current.json"
    session_file.write_text(json.dumps(session, ensure_ascii=False, indent=2))

    # 첫 문제 출력
    q = session["questions"][0]
    total = len(session["questions"])
    _print_question(q)
    if q.get("feedback"):
        print(f"\n[이전 피드백]\n{q['feedback']}")
    print(f"\n문제 1/{total} — 채점: cka grade  |  다음: cka next")
