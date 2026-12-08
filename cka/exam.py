import json
import time
from datetime import datetime, timedelta
from .config import SESSIONS_DIR, EXAM_DISTRIBUTION, EXAM_DURATION_MINUTES
from .generate import generate_question
from .practice import _print_question


def start_exam():
    SESSIONS_DIR.mkdir(parents=True, exist_ok=True)

    session_file = SESSIONS_DIR / "current.json"
    if session_file.exists():
        existing = json.loads(session_file.read_text())
        if existing.get("mode") == "exam":
            print("이미 진행 중인 실전 시험이 있습니다.")
            print("채점: cka grade  |  남은 시간: cka time")
            return

    total = sum(EXAM_DISTRIBUTION.values())
    print(f"\n=== 실전 모드 시작 ===")
    print(f"문제 수: {total}문제  |  시간: {EXAM_DURATION_MINUTES}분")
    print("문제를 생성 중입니다...\n")

    questions = []
    for domain, count in EXAM_DISTRIBUTION.items():
        for i in range(count):
            titles_so_far = [q["title"] for q in questions]
            print(f"  생성 중: [{domain}] {i+1}/{count}", end="\r", flush=True)
            q = generate_question(domain, titles_so_far)
            questions.append(q)

    end_time = datetime.now() + timedelta(minutes=EXAM_DURATION_MINUTES)
    session = {
        "mode": "exam",
        "start_time": datetime.now().isoformat(),
        "end_time": end_time.isoformat(),
        "questions": questions,
        "current_index": 0,
    }
    session_file.write_text(json.dumps(session, ensure_ascii=False, indent=2))

    print(f"\n시험 시작! 종료 시각: {end_time.strftime('%H:%M:%S')}")
    print(f"남은 시간 확인: cka time  |  채점: cka grade\n")

    # 첫 번째 문제 출력
    _print_question(questions[0])
    print(f"\n문제 1/{total} — 다음 문제: cka next  |  채점: cka grade")


def show_time():
    session_file = SESSIONS_DIR / "current.json"
    if not session_file.exists():
        print("진행 중인 시험이 없습니다.")
        return

    session = json.loads(session_file.read_text())
    if session.get("mode") != "exam":
        print("실전 모드가 아닙니다.")
        return

    end_time = datetime.fromisoformat(session["end_time"])
    remaining = end_time - datetime.now()

    if remaining.total_seconds() <= 0:
        print("⚠️  시간이 초과되었습니다! 'cka grade'로 채점하세요.")
        return

    minutes = int(remaining.total_seconds() // 60)
    seconds = int(remaining.total_seconds() % 60)
    total = len(session["questions"])
    idx = session.get("current_index", 0)
    print(f"남은 시간: {minutes}분 {seconds}초  |  진행: {idx+1}/{total}문제")
