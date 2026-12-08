import click
from . import cluster as cl
from .config import CKA_DOMAINS


@click.group(context_settings={"help_option_names": ["-h", "--help"]})
def cli():
    """CKA 시험 연습 도구

    \b
    [클러스터 관리]
      cka start       VM 클러스터 시작 (kubeconfig 자동 설정)
      cka stop        VM 클러스터 중지
      cka status      VM 상태 확인

    \b
    [문제 풀기]
      cka domains     도메인 목록 확인
      cka practice    연습 모드 (도메인 선택 → 문제 1개)
      cka exam        실전 모드 (2시간, 17문제)

    \b
    [채점 / 진행]
      cka grade       현재 문제 채점
      cka next        다음 문제로 이동 (실전/오답노트)
      cka time        남은 시간 확인 (실전 모드)

    \b
    [오답노트]
      cka review      틀린 문제 다시 풀기
    """
    pass


# ── 클러스터 관리 ──────────────────────────────────────

@cli.command()
def start():
    """VM 클러스터 시작"""
    cl.start()


@cli.command()
def stop():
    """VM 클러스터 중지"""
    cl.stop()


@cli.command()
def status():
    """VM 상태 확인"""
    cl.status()


# ── 도메인 목록 ────────────────────────────────────────

@cli.command()
def domains():
    """CKA 도메인 목록 출력"""
    from .config import CKA_DOMAINS
    print("\nCKA 도메인 목록:")
    for key, desc in CKA_DOMAINS.items():
        print(f"  {key:<14} {desc}")
    print()


# ── 연습 모드 ──────────────────────────────────────────

@cli.command()
@click.option("--domain", "-d", type=click.Choice(list(CKA_DOMAINS.keys())), help="연습할 도메인")
def practice(domain):
    """연습 모드: 도메인별 문제 풀기"""
    from .practice import start_practice
    start_practice(domain)


# ── 실전 모드 ──────────────────────────────────────────

@cli.command()
def exam():
    """실전 모드: 2시간 타이머, 17문제"""
    from .exam import start_exam
    start_exam()


@cli.command()
def time():
    """실전 모드 남은 시간 확인"""
    from .exam import show_time
    show_time()


# ── 채점 ───────────────────────────────────────────────

@cli.command()
def grade():
    """현재 문제 채점"""
    from .grade import grade_current
    grade_current()


# ── 오답노트 ───────────────────────────────────────────

@cli.command()
def review():
    """오답노트: 틀린 문제 다시 풀기"""
    from .review import start_review
    start_review()


@cli.command(name="next")
def next_question():
    """다음 문제로 이동 (실전/오답노트 모드)"""
    import json
    from .config import SESSIONS_DIR
    from .practice import _print_question

    session_file = SESSIONS_DIR / "current.json"
    if not session_file.exists():
        print("진행 중인 세션이 없습니다.")
        return

    session = json.loads(session_file.read_text())
    mode = session.get("mode")

    if mode not in ("exam", "review"):
        print("연습 모드에서는 'cka grade' 후 'cka practice'로 새 문제를 받으세요.")
        return

    idx = session.get("current_index", 0) + 1
    questions = session["questions"]

    if idx >= len(questions):
        print("마지막 문제입니다. 'cka grade'로 채점하세요.")
        return

    session["current_index"] = idx
    session_file.write_text(json.dumps(session, ensure_ascii=False, indent=2))

    _print_question(questions[idx])
    print(f"\n문제 {idx+1}/{len(questions)} — 채점: cka grade  |  다음: cka next")


if __name__ == "__main__":
    cli()
