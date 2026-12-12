"""Concurrent evidence writers must not race directory creation."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from swfactory.state import RunState, _ensure_directory


def test_concurrent_writers_share_a_new_control_directory(tmp_path: Path) -> None:
    state = RunState(tmp_path / "run")

    def write(index: int) -> None:
        state.write_control(f"fusion-verification/{index}.json", "{}\n")

    with ThreadPoolExecutor(max_workers=16) as pool:
        list(pool.map(write, range(64)))

    written = sorted((state.root / "fusion-verification").glob("*.json"))
    assert len(written) == 64


def test_ensure_directory_refuses_a_file(tmp_path: Path) -> None:
    blocker = tmp_path / "fusion-verification"
    blocker.write_text("not a directory\n", encoding="utf-8")

    with pytest.raises(NotADirectoryError):
        _ensure_directory(blocker)
