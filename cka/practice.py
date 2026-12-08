import json
import click
from .config import SESSIONS_DIR, CKA_DOMAINS, HISTORY_FILE
from .generate import generate_question


def _load_history(domain: str) -> list[str]:
    if not HISTORY_FILE.exists():
        return []
    import json
    data = json.loads(HISTORY_FILE.read_text())
    return data.get(domain, [])


def _save_history(domain: str, title: str):
    import json
    data = {}
    if HISTORY_FILE.exists():
        data = json.loads(HISTORY_FILE.read_text())
    data.setdefault(domain, [])
    if title not in data[domain]:
        data[domain].append(title)
    HISTORY_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2))


def start_practice(domain: str = None):
    SESSIONS_DIR.mkdir(parents=True, exist_ok=True)

    # 도메인 선택
    if not domain:
        print("\n=== 연습 모드: 도메인 선택 ===")
        for key, desc in CKA_DOMAINS.items():
            print(f"  {key:<14} {desc}")
        domain = click.prompt("\n도메인", type=click.Choice(list(CKA_DOMAINS.keys())))

    print(f"\n[{CKA_DOMAINS[domain]}] 문제 생성 중...", flush=True)

    # 출제 이력 기반 중복 방지
    exclude_titles = _load_history(domain)

    question = generate_question(domain, exclude_titles)
    _save_history(domain, question.get("title", ""))

    # 사전 설정 스크립트 실행
    setup = question.get("setup_script", "").strip()
    if setup:
        print("클러스터 환경 설정 중...", flush=True)
        from .cluster import run_on_master
        code, out = run_on_master(setup)
        if code != 0:
            print(f"[경고] 환경 설정 중 오류 발생:\n{out}")

    # 세션 저장
    session = {"mode": "practice", "question": question}
    (SESSIONS_DIR / "current.json").write_text(json.dumps(session, ensure_ascii=False, indent=2))

    # 문제 출력
    _print_question(question)
    print("\n풀고 나면 'cka grade'로 채점하세요.")


def _print_question(q: dict):
    print("\n" + "=" * 60)
    print(f"[{q['domain'].upper()}] {q['title']}")
    print("=" * 60)
    print(f"\n{q['question']}")
    if q.get("hint"):
        print(f"\n힌트: {q['hint']}")
    print("=" * 60)
