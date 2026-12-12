from __future__ import annotations

import json
from pathlib import Path

import pytest

from swfactory import adherence, stages
from swfactory.agent import ScriptedAgent
from swfactory.blueprint import load
from swfactory.models import Issue
from swfactory.sandbox import LocalSandbox

ROOT = Path(__file__).resolve().parents[1]
ART = "docs/factory/DEMO-1"


def _ctx(tmp_path: Path) -> stages.Ctx:
    bp = load("factory")
    (job,) = bp.jobs({"issues": ["demo/issue.md"]})
    cfg = bp.config(
        job, run_id="verify", agent="scripted", sandbox="local", scm="local", workdir=str(tmp_path / "work")
    )
    work = tmp_path / "work"
    work.mkdir()
    state = stages.RunState(tmp_path / "run")
    state.write_control("base", "HEAD")
    ctx = stages.Ctx(
        cfg=cfg,
        sb=LocalSandbox(work),
        agent=ScriptedAgent([]),
        scm=None,
        issue=Issue(id="DEMO-1", title="x", body="x"),
        run_dir=tmp_path / "run",
        blueprint=bp,
    )
    ctx.write_artifact(f"{ART}/spec.md", "## Requirements\n1. works\n")
    ctx.write_artifact(f"{ART}/plan.json", json.dumps({"files": [], "steps": [], "tests": ["R1: test_works"]}))
    return ctx


def test_matching_diff_and_acceptance_evidence_passes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    ctx = _ctx(tmp_path)
    ctx.write_artifact(
        f"{ART}/trace.json",
        json.dumps(
            {"requirements": [{"requirement": "R1", "planned_tests": [{"test": "test_works"}], "status": "passed"}]}
        ),
    )
    monkeypatch.setattr(stages, "_sh", lambda *_: "src/example.py\n")
    assert adherence.verify_against_spec(ctx, base="base")["verdict"] == "pass"


def test_untested_requirement_is_advisory_but_planned_not_passed_blocks(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ctx = _ctx(tmp_path)
    monkeypatch.setattr(stages, "_sh", lambda *_: "src/example.py\n")
    ctx.write_artifact(
        f"{ART}/trace.json",
        json.dumps({"requirements": [{"requirement": "R1", "planned_tests": [], "status": "untested"}]}),
    )
    report = adherence.verify_against_spec(ctx, base="base")
    assert report["verdict"] == "pass"
    assert report["criteria"][0]["status"] == "untested"
    ctx.write_artifact(
        f"{ART}/trace.json",
        json.dumps(
            {"requirements": [{"requirement": "R1", "planned_tests": [{"test": "test_works"}], "status": "failed"}]}
        ),
    )
    report = adherence.verify_against_spec(ctx, base="base")
    assert report["verdict"] == "block"
    assert "acceptance evidence is failed" in report["blockers"][0]
