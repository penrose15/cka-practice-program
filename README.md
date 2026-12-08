# CKA Practice Tool

개인 Kubernetes 클러스터를 로컬에 띄워 CKA(Certified Kubernetes Administrator) 시험을 연습하는 CLI 도구입니다.  
Claude API로 문제를 동적 생성하고, 실제 클러스터에서 kubectl 명령어로 채점합니다.

> 🤖 Generated with [Claude Code](https://claude.com/claude-code)

---

## 지원 OS

| OS | 지원 여부 |
|----|----------|
| macOS (Apple Silicon / Intel) | ✅ |
| Windows | ❌ (미지원) |
| Linux | ❌ (미지원) |

---

## 사전 설치 항목

| 도구 | 설치 방법 |
|------|----------|
| [Multipass](https://multipass.run) | `brew install --cask multipass` |
| Python 3.9+ | `brew install python` |
| pip | Python 설치 시 포함 |

> Anthropic API 키도 필요합니다. [console.anthropic.com](https://console.anthropic.com)에서 발급받으세요.

---

## 설치

### 1. 저장소 클론

```bash
git clone <repo-url>
cd cka-prac
```

### 2. API 키 설정

```bash
cp .env.example .env
# .env 파일을 열어 ANTHROPIC_API_KEY 값을 입력
```

### 3. CLI 설치

```bash
pip install -e .
```

### 4. Multipass VM 클러스터 세팅 (최초 1회)

```bash
# master / worker VM 생성 후 각각 실행
multipass launch --name cka-master --cpus 2 --memory 2G --disk 20G
multipass launch --name cka-worker --cpus 2 --memory 2G --disk 20G

multipass transfer scripts/setup-common.sh cka-master:.
multipass transfer scripts/setup-common.sh cka-worker:.
multipass exec cka-master -- bash setup-common.sh
multipass exec cka-worker -- bash setup-common.sh

multipass transfer scripts/setup-master.sh cka-master:.
multipass exec cka-master -- bash setup-master.sh
# 출력된 kubeadm join 명령어를 cka-worker에서 실행
```

---

## 사용 방법

### 클러스터 관리

```bash
cka start     # VM 시작 + kubeconfig 자동 설정
cka stop      # VM 중지
cka status    # VM 상태 확인
```

### 연습 모드 (도메인별 1문제씩)

```bash
cka domains                      # 도메인 목록 확인
cka practice                     # 도메인 선택 후 문제 생성
cka practice --domain workloads  # 특정 도메인 바로 시작
cka grade                        # 채점 (통과/실패 + 피드백)
```

### 실전 모드 (2시간, 17문제)

```bash
cka exam      # 시험 시작
cka next      # 다음 문제
cka time      # 남은 시간 확인
cka grade     # 현재 문제 채점
```

### 오답 노트

```bash
cka review    # 틀린 문제 다시 풀기
cka grade     # 채점 (맞히면 오답노트에서 제거)
cka next      # 다음 오답 문제
```

---

## CKA 도메인 구성

| 도메인 키 | 설명 | 비중 |
|----------|------|------|
| `architecture` | Cluster Architecture, Installation & Configuration | 25% |
| `workloads` | Workloads & Scheduling | 15% |
| `networking` | Services & Networking | 20% |
| `storage` | Storage | 10% |
| `troubleshoot` | Troubleshooting | 30% |

---

## 프로젝트 구조

```
cka-prac/
├── cka/                  # CLI 소스 코드
│   ├── main.py           # CLI 엔트리포인트
│   ├── config.py         # 설정 (도메인, 경로 등)
│   ├── cluster.py        # VM 관리 (start/stop/status)
│   ├── generate.py       # Claude API 문제 생성
│   ├── practice.py       # 연습 모드
│   ├── exam.py           # 실전 모드
│   ├── grade.py          # 채점
│   └── review.py         # 오답노트
├── scripts/              # VM 초기 설정 스크립트
├── data/                 # 세션·오답 데이터 (gitignore)
├── .env.example          # API 키 템플릿
├── requirements.txt
└── setup.py
```
