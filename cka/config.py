import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
WRONG_ANSWERS_DIR = DATA_DIR / "wrong_answers"
SESSIONS_DIR = DATA_DIR / "sessions"
HISTORY_FILE = DATA_DIR / "question_history.json"

MASTER_VM = "cka-master"
WORKER_VM = "cka-worker"

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")

CKA_DOMAINS = {
    "architecture": "Cluster Architecture, Installation & Configuration (25%)",
    "workloads":    "Workloads & Scheduling (15%)",
    "networking":   "Services & Networking (20%)",
    "storage":      "Storage (10%)",
    "troubleshoot": "Troubleshooting (30%)",
}

# 실전 모드 도메인별 문제 수 (총 17문제, 비율 반영)
EXAM_DISTRIBUTION = {
    "architecture": 4,
    "workloads":    3,
    "networking":   3,
    "storage":      2,
    "troubleshoot": 5,
}

EXAM_DURATION_MINUTES = 120
