"""Check the live Kubernetes deployment; requires kubectl and a running cluster."""
import json
import subprocess
from pathlib import Path

def run(*args: str) -> str:
    result = subprocess.run(["kubectl", *args], check=True, capture_output=True, text=True, timeout=90)
    return result.stdout.strip()

def main() -> int:
    checks = []
    def record(name: str, fn):
        try:
            detail = fn()
            checks.append({"name": name, "passed": True, "detail": detail})
            print(f"PASS {name}: {detail}")
        except Exception as exc:
            checks.append({"name": name, "passed": False, "detail": str(exc)})
            print(f"FAIL {name}: {exc}")
    record("cluster is reachable", lambda: run("cluster-info").splitlines()[0])
    record("deployment is available", lambda: run("-n", "wine-mlops", "rollout", "status", "deployment/wine-api", "--timeout=120s"))
    record("service, pods and persistent claim exist", lambda: run("-n", "wine-mlops", "get", "service,pods,pvc", "-o", "name"))
    report = {"homework": "hw12", "checks": checks, "passed": all(x["passed"] for x in checks)}
    output = Path("hw12/k8s-check.json")
    output.write_text(json.dumps(report, indent=2) + "\n")
    return 0 if report["passed"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
