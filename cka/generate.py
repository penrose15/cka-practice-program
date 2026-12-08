import json
import anthropic
from .config import ANTHROPIC_API_KEY, CKA_DOMAINS

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

SYSTEM_PROMPT = """You are a CKA (Certified Kubernetes Administrator) exam question generator.
Generate realistic, hands-on CKA exam questions that require kubectl commands or cluster configuration.
Always respond with valid JSON only, no markdown."""

QUESTION_TEMPLATE = """Generate a CKA exam question for the domain: {domain_desc}

Return JSON with this exact structure:
{{
  "domain": "{domain}",
  "title": "short title",
  "question": "detailed problem statement with specific requirements (namespace, name, etc.)",
  "hint": "one-line hint if needed",
  "setup_script": "bash commands to create prerequisite resources on the cluster BEFORE the user starts (e.g. create namespace, deployment, broken config). Use kubectl commands. Empty string if no setup needed.",
  "cleanup_script": "bash commands to delete all resources created by setup_script. Empty string if no setup needed.",
  "grading_script": "bash script that returns exit code 0 if correct, 1 if wrong. Use kubectl commands only.",
  "solution": "step-by-step solution using kubectl commands"
}}

Rules:
- setup_script must actually create all resources the question says 'already exist'
- grading_script: exit 0 = pass, exit 1 = fail
- Use 'kubectl' directly (already configured on master node)
- Example grading: kubectl get pod nginx -n prod --no-headers 2>/dev/null | grep -q Running || exit 1
"""


def generate_question(domain: str, exclude_titles: list[str] = None) -> dict:
    """Claude API로 문제 생성"""
    exclude_titles = exclude_titles or []
    exclude_note = ""
    if exclude_titles:
        recent = exclude_titles[-10:]
        exclude_note = f"\nRecently used question titles (try to vary from these, but not strictly required): {', '.join(recent)}"

    prompt = QUESTION_TEMPLATE.format(
        domain=domain,
        domain_desc=CKA_DOMAINS[domain]
    ) + exclude_note

    message = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=2048,
        messages=[{"role": "user", "content": prompt}],
        system=SYSTEM_PROMPT,
    )

    raw = message.content[0].text.strip()

    # 마크다운 코드블록 제거
    if raw.startswith("```"):
        lines = raw.splitlines()
        raw = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])

    if not raw:
        raise ValueError("API로부터 빈 응답을 받았습니다.")

    return json.loads(raw)


def get_feedback(question: dict, cluster_state: str) -> str:
    """채점 실패 시 클러스터 상태를 보고 피드백 생성"""
    prompt = f"""CKA exam question:
{question['question']}

Current cluster state:
{cluster_state}

The answer is INCORRECT. Provide:
1. What is wrong
2. The correct solution with exact commands
Keep it concise and practical."""

    message = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=512,
        messages=[{"role": "user", "content": prompt}],
    )
    return message.content[0].text.strip()
