"""Teardown keeps the cell's own hook log after the cell is gone.

``deliver`` carries ``.factory/hooks.jsonl`` into the committed artifact chain, so a delivered run
keeps the record of what the agent tried to write and run. A run that ends any other way -- a stage
error, a cancelled DAG task, a cell that was killed or stopped answering -- used to keep nothing:
the log lives inside the disposable cell. These tests pin the teardown copy, and pin that it stays
record-only and cannot fail a teardown.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from swfactory import fork_wave, stages
from swfactory.config import Config
from swfactory.models import Issue, StageError
from swfactory.stages import Ctx

DENY = (
    '{"ts": "2026-12-28T05:00:00+00:00", "tool": "Bash", "path_or_cmd": "git push", '
    '"decision": "deny", "call": "build.1"}\n'
)


class _Cell:
    """The part of ``Sandbox`` teardown touches: a hook log, and a ``close()``."""

    name = "test:cell"
    workdir = "."

    def __init__(self, hooks: str | None, *, unreadable: bool = False) -> None:
        self.hooks = hooks
        self.unreadable = unreadable
        self.closed = False
        self.exists_calls: list[str] = []

    def exists(self, path: str) -> bool:
        self.exists_calls.append(path)
        return self.hooks is not None and path == stages.HOOKS_LOG

    def read(self, path: str) -> str:
        if self.unreadable:
            raise RuntimeError("islo cp failed: the sandbox is gone")
        if self.hooks is None or path != stages.HOOKS_LOG:
            raise FileNotFoundError(path)
        return self.hooks

    def close(self) -> None:
        self.closed = True


def _ctx(tmp_path: Path, cell: _Cell) -> Ctx:
    return Ctx(
        cfg=Config(issue="x"),
        sb=cell,  # type: ignore[arg-type]
        agent=None,  # type: ignore[arg-type]
        scm=None,  # type: ignore[arg-type]
        issue=Issue(id="AUDIT-1", title="t", body="b"),
        run_dir=tmp_path / "run",
    )


def test_teardown_keeps_the_hook_log_after_the_cell_is_closed(tmp_path: Path) -> None:
    cell = _Cell(DENY)
    ctx = _ctx(tmp_path, cell)

    stages.teardown(ctx)

    assert cell.closed
    assert ctx.state.read_audit(stages.AUDIT_HOOK_LOG) == DENY


def test_the_host_copy_is_not_the_committed_chain_and_is_not_mirrored_back(tmp_path: Path) -> None:
    """``state/audit/`` is not the artifact chain: it must not become delivery evidence."""
    cell = _Cell(DENY)
    ctx = _ctx(tmp_path, cell)

    stages.teardown(ctx)

    assert not ctx.state.has_artifact(f"agent/{stages.AUDIT_HOOK_LOG}")
    assert ctx.state.has_audit(stages.AUDIT_HOOK_LOG)


def test_a_cell_without_a_hook_log_writes_nothing(tmp_path: Path) -> None:
    """The scripted agent never runs the hook; no file, no empty file either."""
    cell = _Cell(None)
    ctx = _ctx(tmp_path, cell)

    stages.teardown(ctx)

    assert cell.closed and not ctx.state.has_audit(stages.AUDIT_HOOK_LOG)


def test_an_empty_hook_log_is_not_kept(tmp_path: Path) -> None:
    ctx = _ctx(tmp_path, _Cell(""))

    stages.teardown(ctx)

    assert not ctx.state.has_audit(stages.AUDIT_HOOK_LOG)


def test_a_cell_that_cannot_be_read_never_fails_the_teardown(tmp_path: Path) -> None:
    """A killed or unreachable cell is exactly the ending this copy is for, and it is not an error."""
    cell = _Cell(DENY, unreadable=True)
    ctx = _ctx(tmp_path, cell)

    stages.teardown(ctx)  # must not raise

    assert cell.closed and not ctx.state.has_audit(stages.AUDIT_HOOK_LOG)


def test_the_hook_log_is_read_from_the_cell_it_is_documented_to_live_in(tmp_path: Path) -> None:
    cell = _Cell(DENY)
    stages.teardown(_ctx(tmp_path, cell))

    assert cell.exists_calls == [stages.HOOKS_LOG]
    assert stages.HOOKS_LOG == ".factory/hooks.jsonl"


def test_a_teardown_that_raises_on_fork_debt_still_keeps_the_log(tmp_path: Path) -> None:
    """The one teardown path that raises must not take the audit copy down with it."""
    cell = _Cell(DENY)
    ctx = _ctx(tmp_path, cell)
    real = fork_wave.teardown

    def debt(_ctx: Ctx) -> None:
        raise StageError("sandbox", "teardown could not confirm fork children stopped")

    fork_wave.teardown = debt  # type: ignore[assignment]
    try:
        with pytest.raises(StageError, match="fork children"):
            stages.teardown(ctx)
    finally:
        fork_wave.teardown = real  # type: ignore[assignment]

    assert cell.closed
    assert ctx.state.read_audit(stages.AUDIT_HOOK_LOG) == DENY
