import subprocess
import sys

import pytest

from bench import cli


def test_help_lists_every_stage(capsys):
    with pytest.raises(SystemExit) as exc:
        cli.main(["--help"])
    assert exc.value.code == 0
    out = capsys.readouterr().out
    for stage in ("gen", "run", "grade", "report", "publish"):
        assert stage in out


def test_unknown_stage_is_rejected():
    with pytest.raises(SystemExit) as exc:
        cli.main(["nope"])
    assert exc.value.code == 2


def test_module_entry_point_runs():
    proc = subprocess.run(
        [sys.executable, "-m", "bench.cli", "--help"], capture_output=True, text=True
    )
    assert proc.returncode == 0
    assert "publish" in proc.stdout
