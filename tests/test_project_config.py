from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]

def test_kubernetes_resources_parse():
    for path in (ROOT / "hw12/k8s").glob("*.yaml"):
        assert list(yaml.safe_load_all(path.read_text(encoding="utf-8")))

def test_workflow_has_pull_request_trigger():
    workflow = yaml.safe_load((ROOT / ".github/workflows/ci.yml").read_text())
    triggers = workflow.get("on", workflow.get(True))
    assert "pull_request" in triggers
    assert {"quality", "manifests", "container"} <= set(workflow["jobs"])
