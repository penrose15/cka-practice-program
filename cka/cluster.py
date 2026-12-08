import subprocess
from .config import MASTER_VM, WORKER_VM


def _run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True)


def start():
    print("Starting VMs...")
    for vm in [MASTER_VM, WORKER_VM]:
        r = _run(["multipass", "start", vm])
        if r.returncode == 0:
            print(f"  ✓ {vm} started")
        else:
            print(f"  ✗ {vm} failed: {r.stderr.strip()}")
    sync_kubeconfig()


def sync_kubeconfig():
    """master VM의 kubeconfig를 ~/.kube/config에 병합"""
    import os
    from pathlib import Path

    r = _run(["multipass", "exec", MASTER_VM, "--", "sudo", "cat", "/etc/kubernetes/admin.conf"])
    if r.returncode != 0:
        print("  ⚠ kubeconfig 가져오기 실패 (VM이 아직 준비 중일 수 있습니다)")
        return

    kube_dir = Path.home() / ".kube"
    kube_dir.mkdir(exist_ok=True)
    config_path = kube_dir / "config"
    config_path.write_text(r.stdout)
    config_path.chmod(0o600)
    print("  ✓ kubeconfig 업데이트 완료")


def stop():
    print("Stopping VMs...")
    for vm in [MASTER_VM, WORKER_VM]:
        r = _run(["multipass", "stop", vm])
        if r.returncode == 0:
            print(f"  ✓ {vm} stopped")
        else:
            print(f"  ✗ {vm} failed: {r.stderr.strip()}")


def status():
    r = _run(["multipass", "list"])
    lines = r.stdout.strip().splitlines()
    print("Cluster VM Status:")
    for line in lines:
        if MASTER_VM in line or WORKER_VM in line or "Name" in line:
            print(f"  {line}")


def kubectl(args: list[str]) -> str:
    """master VM에서 kubectl 명령 실행 후 결과 반환"""
    r = _run(["multipass", "exec", MASTER_VM, "--", "sudo", "kubectl"] + args)
    return r.stdout + r.stderr


def run_on_master(script: str) -> tuple[int, str]:
    """master VM에서 bash 스크립트 실행"""
    r = subprocess.run(
        ["multipass", "exec", MASTER_VM, "--", "sudo", "bash", "-c", script],
        capture_output=True, text=True
    )
    return r.returncode, r.stdout + r.stderr
