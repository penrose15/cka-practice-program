import json
from pathlib import Path
from .config import SESSIONS_DIR, WRONG_ANSWERS_DIR
from .cluster import run_on_master, kubectl
from .generate import get_feedback


def grade_question(question: dict) -> tuple[bool, str]:
    """
    채점 실행. (passed, feedback) 반환.
    """
    script = question.get("grading_script", "")
    returncode, output = run_on_master(script)
    passed = (returncode == 0)

    feedback = ""
    if not passed:
        # 클러스터 상태 수집
        state_lines = []
        ns_line = question["question"]
        # 네임스페이스 추출 시도
        import re
        ns_match = re.search(r'namespace[:\s]+(\S+)', question["question"], re.IGNORECASE)
        ns = ns_match.group(1).rstrip(".,") if ns_match else "default"

        state_lines.append(kubectl(["get", "all", "-n", ns]))
        state_lines.append(kubectl(["get", "nodes"]))
        cluster_state = "\n".join(state_lines)

        feedback = get_feedback(question, cluster_state)

    return passed, feedback


def save_wrong_answer(question: dict, feedback: str):
    """틀린 문제를 오답노트에 저장"""
    WRONG_ANSWERS_DIR.mkdir(parents=True, exist_ok=True)
    import time
    filename = f"{question['domain']}_{int(time.time())}.json"
    path = WRONG_ANSWERS_DIR / filename
    data = {**question, "feedback": feedback}
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2))
    return path


def grade_current():
    """현재 세션의 활성 문제 채점"""
    session_file = SESSIONS_DIR / "current.json"
    if not session_file.exists():
        print("진행 중인 문제가 없습니다. 'cka practice' 또는 'cka exam'으로 시작하세요.")
        return

    session = json.loads(session_file.read_text())
    mode = session.get("mode")

    if mode == "practice":
        question = session["question"]
        print(f"\n채점 중... ", end="", flush=True)
        passed, feedback = grade_question(question)

        if passed:
            print("✓ PASS!")
        else:
            print("✗ FAIL")
            print(f"\n[피드백]\n{feedback}")
            path = save_wrong_answer(question, feedback)
            print(f"\n오답노트에 저장됨: {path.name}")

        # 클러스터 정리
        cleanup = question.get("cleanup_script", "").strip()
        if cleanup:
            from .cluster import run_on_master
            run_on_master(cleanup)

        session_file.unlink()

    elif mode == "exam":
        _grade_exam(session, session_file)

    elif mode == "review":
        _grade_review(session, session_file)


def _grade_review(session: dict, session_file: Path):
    """오답노트 현재 문제 채점"""
    idx = session.get("current_index", 0)
    questions = session["questions"]
    files = session.get("files", [])
    question = questions[idx]
    total = len(questions)

    print(f"\n채점 중... ", end="", flush=True)
    passed, feedback = grade_question(question)

    if passed:
        print("✓ PASS!")
        # 오답노트에서 삭제
        if idx < len(files):
            fp = Path(files[idx])
            if fp.exists():
                fp.unlink()
                print("오답노트에서 제거됐습니다.")
    else:
        print("✗ FAIL")
        print(f"\n[피드백]\n{feedback}")
        # 피드백 업데이트
        if idx < len(files):
            fp = Path(files[idx])
            if fp.exists():
                data = json.loads(fp.read_text())
                data["feedback"] = feedback
                fp.write_text(json.dumps(data, ensure_ascii=False, indent=2))

    if idx + 1 < total:
        print(f"\n다음 문제: cka next  ({idx+2}/{total})")
    else:
        print("\n오답노트 세션 완료!")
        session_file.unlink()


def _grade_exam(session: dict, session_file: Path):
    """실전 모드 전체 채점"""
    questions = session["questions"]
    total = len(questions)
    passed_count = 0

    print(f"\n=== 실전 모드 채점 ({total}문제) ===\n")

    for i, q in enumerate(questions, 1):
        print(f"[{i:2}/{total}] {q['title']} ... ", end="", flush=True)
        passed, feedback = grade_question(q)
        q["passed"] = passed
        q["feedback"] = feedback

        if passed:
            passed_count += 1
            print("✓")
        else:
            print("✗")
            save_wrong_answer(q, feedback)

    score = int(passed_count / total * 100)
    print(f"\n=== 결과: {passed_count}/{total} ({score}점) ===")

    if score >= 66:
        print("합격 기준(66점) 통과!")
    else:
        print(f"합격 기준(66점) 미달. 오답노트를 확인하세요: cka review")

    # 틀린 문제 피드백 출력
    failed = [q for q in questions if not q.get("passed")]
    if failed:
        print(f"\n--- 틀린 문제 ({len(failed)}개) ---")
        for q in failed:
            print(f"\n[{q['domain']}] {q['title']}")
            print(q["feedback"])

    session_file.unlink()
