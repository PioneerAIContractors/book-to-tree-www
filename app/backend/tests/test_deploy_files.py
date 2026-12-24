"""The deploy files and the CI workflow (app/README.md, "Ops" and "CI"): each read with its comments stripped, so a
rule written only in a comment does not pass."""

import json
import re
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[3]
DEPLOY = REPO / "app" / "deploy"
WORKFLOW = REPO / ".github" / "workflows" / "app-tests.yml"


def _code(path: Path) -> str:
    """The file without its # comments (a # inside a quoted string or a URL fragment stays)."""
    lines = []
    for line in path.read_text().splitlines():
        if line.lstrip().startswith("#"):
            continue
        lines.append(re.sub(r"\s+#\s.*$", "", line))
    text = "\n".join(lines).strip()
    assert text, f"{path.name} holds nothing but comments"
    return text


def test_deploy_builds_into_dist_new_and_checks_it_before_moving_dist():
    sh = _code(DEPLOY / "deploy.sh")
    assert "set -euo pipefail" in sh
    steps = ["git pull --ff-only", "app/scripts/get_pipeline.sh", "book2tree_app.db_init", "--outDir dist.new",
             "dist.new/index.html", "systemctl restart", 'curl -fsS "$HEALTH_URL"',
             "mv app/frontend/dist app/frontend/dist.prev", "mv app/frontend/dist.new app/frontend/dist"]
    at = [sh.find(s) for s in steps]
    assert -1 not in at, dict(zip(steps, at, strict=True))
    assert at == sorted(at), "the steps run in this order: the page is published only after the API is healthy"
    assert "HEALTH_URL=http://127.0.0.1:8100/api/health" in sh


def test_deploy_never_touches_the_coming_soon_page():
    sh = _code(DEPLOY / "deploy.sh")
    for name in ("index.html\n", "_site", "CNAME", "gh-pages", "assets/"):
        assert name not in sh.replace("dist.new/index.html", "")


def test_the_unit_runs_the_app_on_localhost_with_no_settings_of_its_own():
    unit = _code(DEPLOY / "book2tree-app.service")
    [start] = [ln for ln in unit.splitlines() if ln.startswith("ExecStart=")]
    assert "book2tree_app.app:app" in start and "--host 127.0.0.1" in start and "--port 8100" in start
    assert "Environment" not in unit and "EnvironmentFile" not in unit
    assert "dev_serve" not in unit and "dev_book" not in unit
    assert "MemoryMax=" in unit and "User=ubuntu" in unit


def test_the_caddyfile_serves_the_built_page_and_passes_the_api():
    caddy = _code(DEPLOY / "Caddyfile")
    assert "app.book2tree.com" in caddy
    assert re.search(r"^\s*root \* /home/ubuntu/book2tree-app/app/frontend/dist$", caddy, re.M)
    assert "reverse_proxy 127.0.0.1:8100" in caddy and "try_files {path} /index.html" in caddy


def test_the_policy_names_the_customer_bucket_and_no_other():
    policy = json.loads((DEPLOY / "customer-policy.json").read_text())
    resources = {r for s in policy["Statement"] for r in ([s["Resource"]] if isinstance(s["Resource"], str)
                                                          else s["Resource"])}
    assert resources == {"arn:aws:s3:::book2tree-customers", "arn:aws:s3:::book2tree-customers/*"}
    actions = {a for s in policy["Statement"] for a in s["Action"]}
    assert actions <= {"s3:ListBucket", "s3:GetObject", "s3:PutObject", "s3:DeleteObject"}
    assert all(s["Effect"] == "Allow" for s in policy["Statement"])


def _workflow() -> dict:
    return yaml.safe_load(WORKFLOW.read_text())


def test_ci_checks_out_the_pipeline_at_the_pin_and_never_prints_the_secret():
    backend = _workflow()["jobs"]["backend"]
    pin = next(s for s in backend["steps"] if s.get("id") == "pin")
    assert "app/PIPELINE_COMMIT" in pin["run"]
    [pipe] = [s for s in backend["steps"] if s.get("with", {}).get("path") == "app/pipeline"]
    assert pipe["with"]["ref"] == "${{ steps.pin.outputs.commit }}"
    assert pipe["with"]["ssh-key"] == "${{ secrets.PIPELINE_DEPLOY_KEY }}"
    runs = "\n".join(s.get("run", "") for s in backend["steps"])
    assert "secrets." not in runs and "PIPELINE_DEPLOY_KEY" not in runs
    assert "github.event.pull_request.head.repo.full_name == github.repository" in backend["if"]


def test_ci_runs_the_live_store_test_against_a_postgres_service():
    backend = _workflow()["jobs"]["backend"]
    assert backend["services"]["postgres"]["image"] == "postgres:16"
    [tests] = [s for s in backend["steps"] if "pytest" in s.get("run", "")]
    assert tests["env"]["CUSTOMER_TEST_DATABASE_URL"].startswith("postgresql://b2t_test:b2t_test@localhost:5432/")


def test_ci_runs_the_frontend_gates():
    frontend = _workflow()["jobs"]["frontend"]
    runs = [s.get("run") for s in frontend["steps"]]
    assert runs[-4:] == ["npm ci", "npx vitest run", "npm run build", "npm run lint"]
    assert frontend["defaults"]["run"]["working-directory"] == "app/frontend"
