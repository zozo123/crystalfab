"""CLI declaration must not import the heavy runtime graph.

`swfactory --help` / `improve` / `state` are the fresh-harness path; importing
blueprint/agent/config/runtime/stages (pydantic + provider/sandbox graphs) at
declaration time taxed every invocation ~0.5s. Those subsystems load inside
the commands that use them. Typer defaults spell their literals in cli.py;
this pins the literals against drift from the declaring modules.
"""

from __future__ import annotations

import subprocess
import sys

from swfactory import cli
from swfactory.blueprint import DEFAULT_BLUEPRINT
from swfactory.config import FACTORY_ROOT
from swfactory.dispatch import DEFAULT_INBOX


def test_cli_defaults_match_declaring_modules() -> None:
    assert cli.DEFAULT_BLUEPRINT == DEFAULT_BLUEPRINT
    assert cli.DEFAULT_INBOX == DEFAULT_INBOX
    assert cli.FACTORY_ROOT == FACTORY_ROOT


def test_importing_cli_does_not_load_heavy_subsystems() -> None:
    code = (
        "import sys, swfactory.cli; "
        "heavy = [m for m in ('swfactory.blueprint', 'swfactory.agent', 'swfactory.config', "
        "'swfactory.runtime', 'swfactory.stages', 'swfactory.dispatch', 'swfactory.scm') "
        "if m in sys.modules]; "
        "print(','.join(heavy))"
    )
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True)
    assert result.stdout.strip() == "", f"cli import pulled heavy subsystems: {result.stdout.strip()}"
