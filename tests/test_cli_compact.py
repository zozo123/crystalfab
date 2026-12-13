"""Small stdout, real reports: the paste-and-replay path from the README."""

import json
import os
import shutil
import xml.etree.ElementTree as ET
from html import unescape
from pathlib import Path
from types import SimpleNamespace

import pytest
import typer
from typer.testing import CliRunner

from swfactory import blueprint, cli, doctor, runtime, stages
from swfactory.models import RunReport, StageError

ROOT = Path(__file__).parents[1]
runner = CliRunner()


def compact(*args: str, code: int = 0):
    result = runner.invoke(cli.app, [*args, "--json"])
    assert result.exit_code == code, result.output
    data = json.loads(result.stdout)
    assert result.stdout == json.dumps(data, sort_keys=True, separators=(",", ":")) + "\n"
    return data


def brief(*args: str, code: int = 0, max_lines: int = 4) -> str:
    result = runner.invoke(cli.app, [*args, "--brief"])
    assert result.exit_code == code, result.output
    assert 1 <= len(result.stdout.splitlines()) <= max_lines
    return result.stdout


@pytest.fixture
def local_demo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    for name in list(os.environ):
        if name.startswith("SWF_"):
            monkeypatch.delenv(name)


def test_demo_keeps_evidence_off_stdout(local_demo: None) -> None:
    summary = compact("demo")
    report = json.loads(Path(summary["report"]).read_text())
    assert report["run_id"] == summary["run_id"]
    assert report["tests_passed"] and summary["tests_passed"]
    assert summary["agent"] == "scripted" and summary["status"] == "passed"
    assert report["approvals"] and report["stages"] and "stages" not in summary
    output = brief("demo")
    assert "scripted replay" in output and "report.json" in output
    assert summary["run_id"] in brief("state", "list")
    assert len(compact("state", "list")["runs"]) == 2


def test_demo_never_hides_a_gate_or_swallows_failure(local_demo: None, monkeypatch: pytest.MonkeyPatch) -> None:
    def stop(gate: stages.Gate, ctx: stages.Ctx) -> None:
        print(f"review {gate.artifact}")
        raise StageError("policy", "approval required")

    monkeypatch.setattr(stages, "cli_approver", stop)
    result = runner.invoke(cli.app, ["demo", "--json"])
    assert result.exit_code == 1
    assert "review intent.md" in result.stderr and "approval required" in result.stderr
    assert_failure(json.loads(result.stdout), "failed", "scripted")


def assert_failure(data: dict, status: str, agent: str | None) -> None:
    assert data == {
        "agent": agent,
        "run_id": data["run_id"],
        "report": None,
        "status": status,
        "tests_passed": None,
    }


def test_demo_preflight_and_config_failures(local_demo: None, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PATH", "")  # no islo, and no contact with a live provider
    unavailable = compact("demo", "--real", "--run-id", "demo1234", code=1)
    assert_failure(unavailable, "unavailable", "claude")
    assert unavailable["run_id"] == "demo1234"
    assert_failure(compact("demo", "--sandbox", "invalid", code=2), "config_error", None)

    monkeypatch.setattr(cli, "DEFAULT_BLUEPRINT", "no-such-line")
    missing = compact("demo", code=2)
    assert_failure(missing, "config_error", None)
    assert missing["run_id"] is None


def test_demo_aborted_gate(local_demo: None, monkeypatch: pytest.MonkeyPatch) -> None:
    def prompt(gate: stages.Gate, ctx: stages.Ctx) -> None:
        typer.confirm("approve?")  # EOF from CliRunner

    monkeypatch.setattr(stages, "cli_approver", prompt)
    result = runner.invoke(cli.app, ["demo", "--json"])
    assert result.exit_code == 1 and "approve?" in result.stderr
    assert_failure(json.loads(result.stdout), "aborted", "scripted")


@pytest.mark.parametrize("fail_second", [False, True])
def test_demo_multiple_jobs(local_demo: None, monkeypatch: pytest.MonkeyPatch, fail_second: bool) -> None:
    bp = blueprint.load("factory")
    monkeypatch.setattr(cli, "_load_blueprint", lambda _: bp.model_copy(update={"targets": bp.targets * 2}))
    monkeypatch.setattr(runtime, "ctx_for", lambda cfg, **kwargs: SimpleNamespace(cfg=cfg))

    def fake_run(ctx, **kwargs) -> RunReport:
        cfg = ctx.cfg
        if fail_second and cfg.run_id.endswith("-1"):
            raise StageError("sandbox", "unavailable")
        return RunReport(
            run_id=cfg.run_id,
            issue_id="DEMO-1",
            agent=cfg.agent,
            sandbox=cfg.sandbox,
            scm=cfg.scm,
            stages=[],
            approvals=[],
            tests_passed=True,
        )

    monkeypatch.setattr(cli, "run_ctx", fake_run)
    rows = compact("demo", "--run-id", "demo1234", code=int(fail_second))
    assert [row["run_id"] for row in rows] == ["demo1234-0", "demo1234-1"]
    assert rows[0]["status"] == "passed"
    assert set(rows[0]) == set(rows[1]) == {"agent", "run_id", "report", "status", "tests_passed"}
    if fail_second:
        assert_failure(rows[1], "failed", "scripted")
    else:
        assert rows[1]["status"] == "passed"


def test_state_brief_counts_beyond_the_window(tmp_path: Path) -> None:
    for i in range(55):
        (tmp_path / f"demo{i:04}" / "state").mkdir(parents=True)
    (tmp_path / "scratch").mkdir()
    args = ("state", "list", "--root", str(tmp_path))
    assert brief(*args).endswith("+52 more\n")
    assert brief(*args, "--limit", "2").endswith("+53 more\n")
    assert "latest 5 of 55" in brief(*args, "--attention", "--limit", "5")


def test_doctor_preserves_failure_and_warning(monkeypatch: pytest.MonkeyPatch) -> None:
    checks = [doctor.Check("required", False, fix="install"), doctor.Check("optional", False, required=False)]
    monkeypatch.setattr(doctor, "run_doctor", lambda cfg: checks)
    assert compact("doctor", code=1) == json.loads(doctor.to_json(checks))
    output = brief("doctor", code=1)
    assert "failed: required" in output and "warnings: optional" in output


def test_metrics_empty(tmp_path: Path) -> None:
    args = ("metrics", "--root", str(tmp_path))
    assert "0 runs" in brief(*args)
    assert compact(*args)["runs"] == 0


def test_prompt_is_pasteable_and_matches_public_copy() -> None:
    prompt = brief("prompt", max_lines=8).strip()
    assert len(prompt.splitlines()) == 8
    assert "i install nothing" in prompt and "4421a781c7ab99ab780076a3cf35db25136bd355" in prompt
    data = compact("prompt")
    assert data["prompt"] == prompt
    assert data["words"] == len(prompt.split()) <= 120
    assert data["estimated_tokens"] == (len(prompt) + 3) // 4
    result = runner.invoke(cli.app, ["prompt", "--brief"])
    assert f"{data['words']} words, ~{data['estimated_tokens']} tokens" in result.stderr
    assert prompt in (ROOT / "README.md").read_text()
    assert prompt in unescape((ROOT / "site/index.html").read_text())
    assert len((ROOT / "docs/agent-prompt.md").read_text().split("```text")[1].split("```")[0].split()) <= 120


def test_diagram_regeneration_is_deterministic(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(cli, "FACTORY_ROOT", tmp_path)
    (tmp_path / "site").mkdir()
    shutil.copy(ROOT / "site/gen_diagrams.py", tmp_path / "site")
    paths = compact("diagram", "--regen")
    assert set(paths) == {"bright", "dark"}
    assets = tmp_path / "site/assets"
    assert sorted(assets.iterdir()) == sorted(map(Path, paths.values()))
    first = {mode: Path(path).read_bytes() for mode, path in paths.items()}
    assert first["bright"] != first["dark"]
    result = runner.invoke(cli.app, ["diagram", "--regen"])
    assert result.exit_code == 0 and result.stdout.splitlines() == list(paths.values())
    for mode, content in first.items():
        name = f"diagram-flow-{mode}.svg"
        assert content == (assets / name).read_bytes() == (ROOT / "site/assets" / name).read_bytes()
        svg = ET.fromstring(content)
        labels = [node.text for node in svg.findall(".//{*}text")]
        assert 1 <= len(labels) <= 8
        assert "CrystalFab" in labels and "you decide" in labels
        desc = " ".join(svg.findtext("{*}desc").split())
        for file in ("README.md", "site/index.html"):
            page = (ROOT / file).read_text()
            assert name in page and f'alt="{desc}"' in page


def test_visuals_without_a_source_checkout(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    result = runner.invoke(cli.app, ["movie"])
    assert result.exit_code == 0 and Path(result.stdout.strip()).is_file()
    monkeypatch.setattr(cli, "FACTORY_ROOT", tmp_path)
    assert compact("diagram")["dark"].endswith("/assets/diagram-flow-dark.svg")
    assert runner.invoke(cli.app, ["movie"]).stdout.startswith("https://")
    error = runner.invoke(cli.app, ["diagram", "--regen"])
    assert error.exit_code == 2 and "source checkout" in error.stderr
