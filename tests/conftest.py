"""Suite-wide guards."""

import pytest

from bench.config import ROOT


def _tmp_entries_in_repo_root() -> list[str]:
    return sorted(p.name for p in ROOT.iterdir() if p.name.startswith("tmp"))


@pytest.fixture(scope="session", autouse=True)
def repo_root_has_no_tmp_entries_after_suite():
    """After the whole suite runs, the repo root must hold no tmp* entries.

    Tests must write only under pytest's ``tmp_path`` (or ``.fake/``); a temp dir created in
    the working directory (e.g. ``tempfile.mkdtemp(dir=".")``) once got committed (PR #3).
    A failure here is reported as an error at teardown of the last test.
    """
    yield
    leftovers = _tmp_entries_in_repo_root()
    assert not leftovers, f"tmp* entries left in the repo root after the suite: {leftovers}"
