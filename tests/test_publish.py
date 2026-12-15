"""Publishing: stratified sample, data card, dry-run safety, push gating, write-up number check."""

import json
import random
import re
from collections import Counter
from pathlib import Path

import pytest
import yaml

from bench import cli
from bench.analysis import report
from bench.publish import build as pub
from bench.publish.card import LIMITS
from bench.publish.sample import allocate, stratified_sample, stratum_key
from bench.publish.writeup import check_writeup, numbers_in
from tests.analysis_fixtures import build_world, config, make_case

FACTOR = "identity_condition"

# ------------------------------------------------------------------ sample


def _cases(n=300, seed=3):
    rng = random.Random(seed)
    levels = ["match", "dob_conflict", "country_conflict", "missing_identifiers"]
    return [
        make_case(
            i,
            rng.choice(["ESCALATE", "CLEAR", "CLEAR"]),
            identity_condition=rng.choice(levels),
        )
        for i in range(1, n + 1)
    ]


def test_sample_is_proportionally_stratified_and_deterministic():
    cases = _cases()
    s1 = stratified_sample(cases, 100, 20261214, FACTOR)
    s2 = stratified_sample(list(reversed(cases)), 100, 20261214, FACTOR)
    assert [c["case_id"] for c in s1] == [c["case_id"] for c in s2]  # input order irrelevant
    ids = [c["case_id"] for c in s1]
    assert len(ids) == 100 == len(set(ids)) and ids == sorted(ids)
    pop = Counter(stratum_key(c, FACTOR) for c in cases)
    got = Counter(stratum_key(c, FACTOR) for c in s1)
    assert set(got) == set(pop)  # every stratum represented
    for k, size in pop.items():
        assert abs(got[k] - size * 100 / len(cases)) < 1  # within one case of proportional


def test_sample_changes_with_the_seed_but_not_its_allocation():
    cases = _cases()
    a = stratified_sample(cases, 100, 1, FACTOR)
    b = stratified_sample(cases, 100, 2, FACTOR)
    assert [c["case_id"] for c in a] != [c["case_id"] for c in b]
    assert Counter(stratum_key(c, FACTOR) for c in a) == Counter(stratum_key(c, FACTOR) for c in b)


def test_small_population_is_returned_whole():
    cases = _cases(30)
    assert len(stratified_sample(cases, 100, 1, FACTOR)) == 30


@pytest.mark.parametrize(
    "sizes,n",
    [
        ({("a",): 1, ("b",): 1, ("c",): 298}, 100),  # tiny strata still get one each
        ({("a",): 50, ("b",): 50}, 3),
        ({("a",): 10, ("b",): 20, ("c",): 30}, 7),
        ({("a",): 0, ("b",): 5}, 3),
    ],
)
def test_allocation_sums_to_n_and_respects_stratum_sizes(sizes, n):
    alloc = allocate(sizes, n)
    assert sum(alloc.values()) == n
    assert all(0 <= alloc.get(k, 0) <= s for k, s in sizes.items())
    if n >= sum(1 for s in sizes.values() if s):
        assert all(alloc.get(k, 0) >= 1 for k, s in sizes.items() if s)


# ------------------------------------------------------------------ a full world to publish


def _write_handcheck(root: Path, cases: list[dict], agree: str = "yes", n: int = 60):
    lines = ["case_id,decision_truth,agree,comment"]
    lines += [f"{c['case_id']},{c['truth']['decision']},{agree}," for c in cases[:n]]
    (root / "labels").mkdir(exist_ok=True)
    (root / "labels/cases_handcheck_60.csv").write_text("\n".join(lines) + "\n")


@pytest.fixture
def world(tmp_path):
    w = build_world(tmp_path, n_cases=120, runs=2)
    report.write(report.build(config(tmp_path, runs=2)), tmp_path / "report")
    (tmp_path / "data/sop_v1.md").write_text("SOP v1 text\n")
    _write_handcheck(tmp_path, w["cases"])
    cfg = pub.load_publish_config()
    cfg["inputs"] = {
        **cfg["inputs"],
        "results": str(tmp_path / "report/results.json"),
        "sop": str(tmp_path / "data/sop_v1.md"),
        "handcheck": str(tmp_path / "labels/cases_handcheck_60.csv"),
        "writeup": str(tmp_path / "docs/writeup.md"),
        "writeup_numbers": str(tmp_path / "report/writeup_numbers.md"),
        "results_md": str(tmp_path / "report/results.md"),
    }
    cfg["output"] = {"dir": str(tmp_path / "publish/hf")}
    return tmp_path, cfg


def test_ready_world_builds_with_no_problems(world):
    root, cfg = world
    b = pub.build(cfg)
    assert b.problems == []
    assert sorted(b.files) == ["README.md", "data/sample.jsonl", "sop_v1.md"]
    rows = [json.loads(x) for x in b.files["data/sample.jsonl"].decode().splitlines()]
    assert len(rows) == 100 and [r["case_id"] for r in rows] == b.sample_ids
    assert b.files["sop_v1.md"] == b"SOP v1 text\n"


# ------------------------------------------------------------------ card


def _card(world) -> str:
    return pub.build(world[1]).files["README.md"].decode()


def test_card_yaml_metadata(world):
    card = _card(world)
    assert card.startswith("---\n")
    meta = yaml.safe_load(card.split("---\n")[1])
    assert meta["license"] == "cc-by-4.0"
    assert meta["language"] == ["en"]
    assert meta["configs"][0]["data_files"][0]["path"] == "data/sample.jsonl"


def test_card_has_every_required_section(world):
    card = _card(world)
    for heading in (
        "## Task",
        "## Dataset structure",
        "## How the cases were generated",
        "## How the labels were made",
        "## Difficulty factors",
        "## Results",
        "## Limits",
        "## Related work",
        "## License",
    ):
        assert heading in card, heading
    limits = card.split("## Limits")[1].split("## ")[0]
    for name in (
        "Synthetic",
        "Fictional",
        "One alert type",
        "English",
        "Not reviewed by a compliance expert",
    ):
        assert f"**{name}.**" in limits
    assert len(LIMITS) == 5


def test_card_cites_kybench_and_makes_no_first_claim(world):
    card = _card(world)
    related = card.split("## Related work")[1]
    assert "KYBench" in related and "Taktile" in related and "April 2026" in related
    assert not re.search(r"\bfirst\b", card, re.IGNORECASE)


def test_card_results_come_from_results_json(world):
    root, cfg = world
    r = json.loads((root / "report/results.json").read_text())
    card = _card(world)
    from bench.analysis.fmt import pct_ci, usd

    for m, x in r["models"].items():
        assert f"| {m} | {pct_ci(x['accuracy'])} |" in card
        assert usd(x["cost_per_1k_alerts_usd"]["est"]) in card
    assert "agreed with the label on 60 of 60" in card


def test_card_counts_come_from_the_sample(world):
    root, cfg = world
    b = pub.build(cfg)
    rows = [json.loads(x) for x in b.files["data/sample.jsonl"].decode().splitlines()]
    esc = sum(r["truth"]["decision"] == "ESCALATE" for r in rows)
    card = b.files["README.md"].decode()
    assert f"sample of 100 of the 120 cases ({esc} ESCALATE, {100 - esc} CLEAR)" in card


# ------------------------------------------------------------------ readiness gate


def test_not_ready_when_handcheck_missing_or_disagrees(world):
    root, cfg = world
    cases = [json.loads(x) for x in (root / "data/cases/cases_v1.jsonl").read_text().splitlines()]
    _write_handcheck(root, cases, agree="")
    assert any("V-4" in p for p in pub.build(cfg).problems)
    assert "hand-check of a stratified 60-case sample is pending" in _card(world)
    _write_handcheck(root, cases, agree="no", n=1)
    assert any("agrees on 0 of 1" in p for p in pub.build(cfg).problems)


def test_not_ready_when_results_are_pending_or_too_small(world):
    root, cfg = world
    (root / "labels/notes_human_60.csv").unlink()
    report.write(report.build(config(root, runs=2)), root / "report")
    assert any("note quality is pending" in p for p in pub.build(cfg).problems)
    cfg["dataset"]["sample_size"] = 500
    assert any("not 500" in p for p in pub.build(cfg).problems)


def test_cases_changed_after_the_report_are_refused(world):
    root, cfg = world
    p = root / "data/cases/cases_v1.jsonl"
    p.write_text(p.read_text() + "\n")
    with pytest.raises(ValueError, match="changed since report/results.json was built"):
        pub.build(cfg)


# ----------------------------------------------------------------- hand-check tied to the case file


def test_handcheck_must_list_real_distinct_current_cases(world):
    root, cfg = world
    cases = [json.loads(x) for x in (root / "data/cases/cases_v1.jsonl").read_text().splitlines()]
    hc = root / "labels/cases_handcheck_60.csv"
    hc.write_text(
        "case_id,decision_truth,agree,comment\n"
        + "".join(f"FCB-9{i:03d},CLEAR,yes,\n" for i in range(60))
    )
    assert any("not in the published case file" in p for p in pub.build(cfg).problems)
    c = cases[0]
    hc.write_text(
        "case_id,decision_truth,agree,comment\n"
        + f"{c['case_id']},{c['truth']['decision']},yes,\n" * 60
    )
    assert any("more than once" in p for p in pub.build(cfg).problems)
    flipped = {"ESCALATE": "CLEAR", "CLEAR": "ESCALATE"}
    hc.write_text(
        "case_id,decision_truth,agree,comment\n"
        + "".join(f"{c['case_id']},{flipped[c['truth']['decision']]},yes,\n" for c in cases[:60])
    )
    problems = pub.build(cfg).problems
    assert any("no longer matches the cases" in p for p in problems)
    assert "agreed with the label" not in _card(world)


# ------------------------------------------------------------------ card wording


def _with(results_path: Path, mutate) -> None:
    r = json.loads(results_path.read_text())
    mutate(r)
    results_path.write_text(json.dumps(r))


def test_card_kappa_just_below_threshold_never_prints_as_the_threshold(world):
    root, cfg = world
    rp = root / "report/results.json"

    def m(r):
        g = r["design"]["grader"]
        r["grader_agreement"]["graders"][g]["kappa"] = {
            "est": 0.597,
            "lo": 0.41,
            "hi": 0.78,
            "n": 60,
        }
        r["grader_agreement"]["grader_verdict"] = "not_reliable"
        r["grader_agreement"]["grader_reliable"] = False

    _with(rp, m)
    card = _card(world)
    assert "κ 0.597 (0.41–0.78), raw agreement" in card
    assert "(below the project's 0.6 threshold" in card


def test_card_explains_every_zero_width_cell_per_model(world):
    root, cfg = world
    rp = root / "report/results.json"

    def m(r):
        a, b = list(r["models"])[:2]
        r["models"][a]["accuracy"] = {"est": 1.0, "lo": 1.0, "hi": 1.0, "n": 120}
        r["models"][a]["accuracy_wilson_reference"] = {"k": 120, "n": 120, "lo": 0.969, "hi": 1.0}
        r["models"][b]["accuracy"] = {"est": 0.0, "lo": 0.0, "hi": 0.0, "n": 120}
        r["models"][b]["accuracy_wilson_reference"] = {"k": 0, "n": 120, "lo": 0.0, "hi": 0.031}

    _with(rp, m)
    card = _card(world)
    names = list(json.loads(rp.read_text())["models"])[:2]
    assert f"{names[0]} 120/120 cases: 96.9%–100.0%" in card
    assert f"{names[1]} 0/120 cases: 0.0%–3.1%" in card


def test_card_footnote_appears_for_a_zero_width_recall_alone(world):
    root, cfg = world
    rp = root / "report/results.json"
    _with(
        rp,
        lambda r: r["models"][next(iter(r["models"]))].update(
            escalation_recall={"est": 1.0, "lo": 1.0, "hi": 1.0, "n": 60}
        ),
    )
    assert "† Zero-width interval" in _card(world)


def test_card_not_validated_grader_is_not_called_pending(world):
    root, cfg = world
    (root / "grades/gemini_pro.jsonl").write_text("")
    report.write(report.build(config(root, runs=2)), root / "report")
    b = pub.build(cfg)
    card = b.files["README.md"].decode()
    assert "could not be validated against the human labels" in card
    assert "pending" not in card.split("## Results")[1].split("## Limits")[0]


# ------------------------------------------------------------------ output-dir safety


@pytest.mark.parametrize("where", [".", "bench", "data", ".."])
def test_out_dir_inside_the_repo_or_above_it_is_refused(where):
    with pytest.raises(pub.BuildError, match="refusing to write"):
        pub.check_out_dir(pub.ROOT / where)


def test_cli_out_dir_dot_touches_nothing(world, monkeypatch, capsys):
    root, cfg = world
    monkeypatch.setattr(pub, "load_publish_config", lambda path=None: cfg)
    before = sorted(p.relative_to(pub.ROOT) for p in (pub.ROOT / "data").rglob("*"))
    assert cli.main(["publish", "--out-dir", "."]) == 2
    assert "repo root" in capsys.readouterr().err
    assert sorted(p.relative_to(pub.ROOT) for p in (pub.ROOT / "data").rglob("*")) == before


def test_write_replaces_only_build_files(tmp_path):
    out = tmp_path / "hf"
    (out / "data").mkdir(parents=True)
    (out / "data/sample.jsonl").write_text("stale")
    (out / "data/notes.txt").write_text("not ours")
    (out / ".env").write_text("SECRET=1")
    pub.write(pub.Build({"README.md": b"x", "data/sample.jsonl": b"y", "sop_v1.md": b"z"}), out)
    assert (out / "data/sample.jsonl").read_bytes() == b"y"
    assert (out / "data/notes.txt").read_text() == "not ours"
    assert (out / ".env").exists()


def test_write_refuses_a_symlinked_data_dir(tmp_path):
    out, elsewhere = tmp_path / "hf", tmp_path / "elsewhere"
    out.mkdir()
    elsewhere.mkdir()
    (out / "data").symlink_to(elsewhere)
    with pytest.raises(pub.BuildError, match="symlink"):
        pub.write(pub.Build({"data/sample.jsonl": b"y"}), out)
    assert list(elsewhere.iterdir()) == []


@pytest.mark.parametrize(
    "mutate,msg",
    [
        (lambda root, cfg: cfg.update(dataset={}), "config/publish.toml is missing 'repo_id'"),
        (lambda root, cfg: (root / "report/results.json").write_text("{}"), "expected format"),
        (lambda root, cfg: (root / "report/results.json").write_text("{oops"), "cannot read"),
        (lambda root, cfg: (root / "data/sop_v1.md").unlink(), "cannot read the SOP"),
    ],
)
def test_bad_inputs_give_clean_messages(world, monkeypatch, capsys, mutate, msg):
    root, cfg = world
    mutate(root, cfg)
    monkeypatch.setattr(pub, "load_publish_config", lambda path=None: cfg)
    assert cli.main(["publish"]) == 2
    assert msg in capsys.readouterr().err


def test_missing_config_gives_a_clean_message(capsys):
    assert cli.main(["publish", "--config", "/nonexistent/publish.toml"]) == 2
    assert "cannot read publish config" in capsys.readouterr().err


# ------------------------------------------------------------------ Hugging Face (fake hub)


class FakeHub:
    """Simulates the Hub for one fine-grained token that manages only repos it created."""

    def __init__(self, *, exists=False, owned=True, private=True, tags=None, visible=None):
        self.exists, self.owned, self.private = exists, owned, private
        self.visible = (not private or owned) if visible is None else visible
        self.tags = dict(tags or {})
        self.head = "c0" if exists else None
        self.calls = []

    def _errs(self):
        from huggingface_hub.errors import HfHubHTTPError, RepositoryNotFoundError

        return HfHubHTTPError, RepositoryNotFoundError

    def _http(self, status):
        http_error, not_found = self._errs()
        resp = type("R", (), {"status_code": status, "headers": {}, "url": "u", "request": None})()
        cls = not_found if status == 404 else http_error
        e = cls.__new__(cls)
        Exception.__init__(e, f"HTTP {status}")
        e.response = resp
        return e

    def repo_info(self, repo_id, repo_type=None):
        self.calls.append("repo_info")
        if not self.exists or not self.visible:
            raise self._http(404)
        return type("I", (), {"private": self.private, "sha": self.head})()

    def create_repo(self, repo_id, repo_type=None, private=None, exist_ok=False):
        self.calls.append(("create_repo", private, exist_ok))
        if self.exists:
            raise self._http(409)
        self.exists, self.owned, self.private, self.visible, self.head = (
            True,
            True,
            private,
            True,
            "c0",
        )

    def update_repo_settings(self, repo_id, repo_type=None, private=None):
        self.calls.append(("update_repo_settings", private))
        if not self.owned:
            raise self._http(403)
        self.private = private

    def list_repo_refs(self, repo_id, repo_type=None):
        self.calls.append("list_repo_refs")
        tags = [type("T", (), {"name": k, "target_commit": v})() for k, v in self.tags.items()]
        return type("Refs", (), {"tags": tags})()

    def upload_folder(self, **k):
        self.calls.append(("upload_folder", k))
        if not self.owned:
            raise self._http(403)
        self.head = f"c{len(self.calls)}"
        return type("C", (), {"oid": self.head, "commit_url": "u"})()

    def create_tag(self, repo_id, repo_type=None, tag=None, revision=None, exist_ok=False):
        self.calls.append(("create_tag", tag, revision, exist_ok))
        if tag in self.tags:
            raise self._http(409)
        self.tags[tag] = revision


FILES = ["README.md", "data/sample.jsonl", "sop_v1.md"]
REPO = "srajeev7638/namesake-v1"


def test_push_creates_the_repo_private_with_the_token_and_uploads_only_build_files(tmp_path):
    from bench.publish import hub

    api = FakeHub()
    res = hub.push(tmp_path, FILES, REPO, "v1", "tok", api=api)
    assert ("create_repo", True, False) in api.calls  # private, never assumed to exist
    up = next(c[1] for c in api.calls if c[0] == "upload_folder")
    assert up["allow_patterns"] == FILES and up["delete_patterns"] == ["*"]
    assert not any(c[0] == "create_tag" for c in api.calls if isinstance(c, tuple))
    assert api.private and res["repo"] == "created"
    assert res["url"] == "https://huggingface.co/datasets/srajeev7638/namesake-v1"


def test_re_push_of_an_owned_repo_keeps_it_private(tmp_path):
    from bench.publish import hub

    api = FakeHub(exists=True, owned=True, private=True)
    res = hub.push(tmp_path, FILES, REPO, "v1", "tok", api=api)
    assert ("update_repo_settings", True) in api.calls and res["repo"] == "existing"


def test_existing_private_repo_not_created_by_the_token_is_refused(tmp_path):
    from bench.publish import hub

    api = FakeHub(exists=True, owned=False, private=True)  # invisible: 404, then 409
    with pytest.raises(hub.PublishError, match="was not created by this token"):
        hub.push(tmp_path, FILES, REPO, "v1", "tok", api=api)
    assert not any(isinstance(c, tuple) and c[0] == "upload_folder" for c in api.calls)


def test_existing_public_repo_not_created_by_the_token_is_refused(tmp_path):
    from bench.publish import hub

    api = FakeHub(exists=True, owned=False, private=False)  # visible, but 403 on write
    with pytest.raises(hub.PublishError, match="was not created by this token"):
        hub.push(tmp_path, FILES, REPO, "v1", "tok", api=api)
    assert not any(isinstance(c, tuple) and c[0] == "upload_folder" for c in api.calls)


def test_push_never_edits_a_published_tag_and_changes_nothing(tmp_path):
    from bench.publish import hub

    api = FakeHub(exists=True, owned=True, private=False, tags={"v1": "c0"})
    with pytest.raises(hub.PublishError, match="already tagged v1.*Nothing was changed"):
        hub.push(tmp_path, FILES, REPO, "v1", "tok", api=api)
    assert api.private is False  # a public dataset is not hidden by a refused push
    assert not any(isinstance(c, tuple) for c in api.calls)


def test_make_public_tags_the_reviewed_commit_then_flips(tmp_path):
    from bench.publish import hub

    api = FakeHub()
    hub.push(tmp_path, FILES, REPO, "v1", "tok", api=api)
    reviewed = api.head
    res = hub.make_public(REPO, "v1", "tok", api=api)
    assert api.tags == {"v1": reviewed} and api.private is False
    assert res["commit"] == reviewed
    order = [c[0] for c in api.calls if isinstance(c, tuple)]
    assert order.index("create_tag") < len(order) - 1 and order[-1] == "update_repo_settings"


def test_make_public_refuses_missing_already_public_or_moved_tag():
    from bench.publish import hub

    with pytest.raises(hub.PublishError, match="run `bench publish --push` first"):
        hub.make_public(REPO, "v1", "tok", api=FakeHub())
    with pytest.raises(hub.PublishError, match="already public and tagged v1"):
        hub.make_public(
            REPO, "v1", "tok", api=FakeHub(exists=True, private=False, tags={"v1": "c0"})
        )
    with pytest.raises(hub.PublishError, match="never moved"):
        hub.make_public(REPO, "v1", "tok", api=FakeHub(exists=True, tags={"v1": "old"}))


def test_make_public_resumes_when_the_tag_is_already_on_the_reviewed_commit():
    from bench.publish import hub

    api = FakeHub(exists=True, tags={"v1": "c0"})
    hub.make_public(REPO, "v1", "tok", api=api)
    assert api.private is False
    assert not any(isinstance(c, tuple) and c[0] == "create_tag" for c in api.calls)


@pytest.fixture
def no_hub(monkeypatch):
    """Any attempt to construct a Hugging Face client fails the test."""
    import huggingface_hub

    def boom(*a, **k):
        raise AssertionError("HfApi constructed: something tried to reach Hugging Face")

    monkeypatch.setattr(huggingface_hub, "HfApi", boom)


def _cli(world, monkeypatch, *extra):
    root, cfg = world
    monkeypatch.setattr(pub, "load_publish_config", lambda path=None: cfg)
    return cli.main(["publish", "--out-dir", str(root / "publish/hf"), *extra])


def test_dry_run_writes_locally_and_nothing_remote(world, monkeypatch, no_hub, capsys):
    monkeypatch.setenv("HF_TOKEN", "hf_not_used")
    assert _cli(world, monkeypatch) == 0
    root, _ = world
    assert (root / "publish/hf/README.md").is_file()
    assert (root / "publish/hf/data/sample.jsonl").is_file()
    assert "dry run: nothing sent to Hugging Face" in capsys.readouterr().out


def test_push_without_token_is_refused(world, monkeypatch, no_hub, capsys):
    monkeypatch.delenv("HF_TOKEN", raising=False)
    assert _cli(world, monkeypatch, "--push") == 2
    assert "HF_TOKEN is not set" in capsys.readouterr().err


def test_make_public_without_token_is_refused(world, monkeypatch, no_hub, capsys):
    monkeypatch.delenv("HF_TOKEN", raising=False)
    assert _cli(world, monkeypatch, "--make-public") == 2
    assert "HF_TOKEN is not set" in capsys.readouterr().err


def test_push_of_a_not_ready_build_is_refused(world, monkeypatch, no_hub, capsys):
    monkeypatch.setenv("HF_TOKEN", "hf_x")
    root, cfg = world
    cfg["dataset"]["sample_size"] = 500
    assert _cli(world, monkeypatch, "--push") == 3
    assert "refusing to push" in capsys.readouterr().err


def test_cli_push_prints_private_url_and_never_the_token(world, monkeypatch, capsys):
    from bench.publish import hub

    api = FakeHub()
    real_push = hub.push
    monkeypatch.setenv("HF_TOKEN", "hf_secret")
    monkeypatch.setattr(hub, "push", lambda *a, **k: real_push(*a, api=api))
    assert _cli(world, monkeypatch, "--push") == 0
    out = capsys.readouterr()
    assert "PRIVATE): https://huggingface.co/datasets/srajeev7638/namesake-v1" in out.out
    assert "bench publish --make-public" in out.out
    assert "hf_secret" not in out.out + out.err
    assert api.private is True


def test_cli_push_reports_a_repo_the_token_does_not_own(world, monkeypatch, capsys):
    from bench.publish import hub

    real_push = hub.push
    monkeypatch.setenv("HF_TOKEN", "hf_x")
    monkeypatch.setattr(
        hub, "push", lambda *a, **k: real_push(*a, api=FakeHub(exists=True, owned=False))
    )
    assert _cli(world, monkeypatch, "--push") == 2
    assert "was not created by this token" in capsys.readouterr().err


# ------------------------------------------------------------------ write-up check

NUMS = (
    "- gemini_flash decision accuracy: 74.3% (65.3–82.7%)\n"
    "- Cases: 1,500; cost $9.21; 30/30 cases\n"
    "- gemini_flash − gemini_pro: −2.0 pp (−4.1 to +0.3)\n"
    "- Served model version: gemini-3.8-flash (version numbers 3.8)\n"
)


def ok(text, *, md="", extra=()):
    return check_writeup(text, NUMS, md, extra=extra)


def test_writeup_numbers_in_results_pass():
    assert ok("Gemini Flash was right 74.3% of the time (65.3–82.7%) on 1,500 cases.") == []
    assert ok("Gemini 3.8 Flash got 30/30; Flash trailed Pro by 2.0 points.") == []
    assert ok("The difference was −2.0 pp, costing $9.21.") == []


def test_writeup_number_not_in_results_fails():
    assert ok("It was right 75% of the time.") == ["line 1: 75%"]


def test_ranges_and_ratios_check_both_ends():
    assert ok("an interval of 65.3-99.4%") == ["line 1: 99.4%"]
    assert ok("it got 30/37 cases") == ["line 1: 37"]


def test_unit_suffixes_are_read_through_or_flagged():
    assert ok("answered in 450ms") == ["line 1: 450"]
    assert ok("7.9x cheaper") == ["line 1: 7.9"]
    assert ok("ranked 4th") == ["line 1: 4"]
    assert ok("costs $13k") == ["line 1: $13k (ambiguous: write the number out)"]


def test_an_explicit_sign_must_match():
    assert ok("Flash beat Pro by +2.0 pp") == ["line 1: +2.0"]


def test_units_must_match_when_written():
    assert ok("it cost 74.3% more") == []  # 74.3 is an allowed percentage
    assert ok("it cost $74.30") == ["line 1: $74.30"]  # but not an allowed dollar amount


def test_identifiers_urls_code_and_a_final_references_section_are_skipped():
    text = (
        "Per FR-4 and S-1 (see https://x.io/a/99), run `bench gen --n 300`, p50 latency.\n"
        "```\nrun 12345\n```\n"
        "## 6. References\n"
        "Taktile, KYBench, April 2026.\n"
    )
    assert ok(text) == []


def test_a_number_alone_in_backticks_is_still_checked():
    assert ok("right `71.4%` of the time") == ["line 1: 71.4%"]


def test_references_exemption_only_for_the_last_exactly_named_heading():
    assert ok("## References and scope\n71.4% was the score\n") == ["line 2: 71.4%"]
    assert ok("## Sources of error\n71.4%\n") == ["line 2: 71.4%"]
    assert ok("## References\nx\n## Results\n71.4%\n") == ["line 4: 71.4%"]
    assert ok("```\n# sources: config\n```\n71.4%\n") == ["line 4: 71.4%"]


def test_results_md_headings_tables_headers_and_inputs_do_not_widen_the_allowed_set():
    md = (
        "## Inputs\n\n| a | b |\n|---|---|\n| sha | `12345` |\n\n"
        "## 1. Accuracy\n\n| Model | sha256 (first 12) |\n|---|---|\n| x | 88.6% |\n"
    )
    assert ok("88.6% of cases", md=md) == []
    assert ok("12 cases wrong", md=md) == ["line 1: 12"]


def test_extra_numbers_allow_list_by_value_or_as_written():
    assert ok("unlike a 70B open model with 128 layers") == [
        "line 1: 70B (ambiguous: write the number out)",
        "line 1: 128",
    ]
    assert ok("unlike a 70B open model with 128 layers", extra=("70B", "128")) == []


def test_dates_are_not_checked():
    text = "KYBench (April 2026). Run on 12 December 2026, i.e. 2026-12-12 (December 12, 2026)."
    assert ok(text) == []


def test_references_section_keeps_its_subsections_but_not_later_sections():
    text = (
        "## References\n### Papers\nTaktile, KYBench, arXiv:2604.01234, 21 pages.\n"
        "## Appendix\n99.9% of cases\n"
    )
    assert ok(text) == ["line 5: 99.9%"]


def test_underscore_emphasis_does_not_hide_a_number():
    assert ok("right _71.4%_ of the time and on __37__ cases") == ["line 1: 71.4%", "line 1: 37"]
    assert ok("gemini_4 is an identifier") == []


def test_unit_words_and_range_partners_must_match_the_unit():
    assert ok("right 9.21 percent of the time") == ["line 1: 9.21"]  # 9.21 is a dollar amount
    assert ok("Flash trailed Pro by 74.3 pp") == ["line 1: 74.3"]  # 74.3 is a percentage
    assert ok("an interval of 9.21–74.3%") == ["line 1: 9.21"]
    assert ok("right 74.3 percent of the time, 2.0 points behind Pro") == []


def test_numbers_in_reports_forms():
    assert [(raw, str(v)) for raw, v, _, _ in numbers_in("−2.0 pp, $1,234.50 and 7%")] == [
        ("−2.0", "-2.0"),
        ("$1,234.50", "1234.50"),
        ("7%", "7"),
    ]


def test_cli_check_writeup(world, monkeypatch, capsys):
    root, cfg = world
    monkeypatch.setattr(pub, "load_publish_config", lambda path=None: cfg)
    assert cli.main(["publish", "--check-writeup"]) == 0  # no write-up yet
    (root / "docs").mkdir()
    r = json.loads((root / "report/results.json").read_text())
    from bench.analysis.fmt import pct

    acc = pct(r["models"]["gemini_pro"]["accuracy"]["est"])
    (root / "docs/writeup.md").write_text(f"Gemini Pro was right {acc} of the time.\n")
    assert cli.main(["publish", "--check-writeup"]) == 0
    (root / "docs/writeup.md").write_text("Gemini Pro was right 99.9% of the time.\n")
    assert cli.main(["publish", "--check-writeup"]) == 1
    assert "99.9%" in capsys.readouterr().err


# ------------------------------------------------------------------ Hub failures and warnings


def test_invalid_token_gives_a_clear_message(tmp_path):
    from bench.publish import hub

    class BadToken(FakeHub):
        def repo_info(self, repo_id, repo_type=None):
            http_error, _ = self._errs()
            e = self._http(401)
            e.__class__ = http_error  # the Hub's "Invalid credentials" 401 is a plain HTTP error
            raise e

    for call in (
        lambda: hub.push(tmp_path, FILES, REPO, "v1", "bad", api=BadToken()),
        lambda: hub.make_public(REPO, "v1", "bad", api=BadToken()),
    ):
        with pytest.raises(hub.PublishError, match="rejected HF_TOKEN"):
            call()


def test_transport_and_server_errors_become_clear_messages(tmp_path):
    from bench.publish import hub

    class Down(FakeHub):
        def repo_info(self, repo_id, repo_type=None):
            raise ConnectionError("network unreachable")

    class Flaky(FakeHub):
        def upload_folder(self, **k):
            raise self._http(500)

    with pytest.raises(hub.PublishError, match="ConnectionError.*safe to rerun"):
        hub.push(tmp_path, FILES, REPO, "v1", "tok", api=Down())
    with pytest.raises(hub.PublishError, match="HTTP 500.*safe to rerun"):
        hub.push(tmp_path, FILES, REPO, "v1", "tok", api=Flaky())


def test_correction_push_warns_that_the_public_dataset_is_now_private(world, monkeypatch, capsys):
    from bench.publish import hub

    root, cfg = world
    cfg["dataset"]["revision_tag"] = "v1.1"
    api = FakeHub(exists=True, owned=True, private=False, tags={"v1": "c0"})
    real_push = hub.push
    monkeypatch.setenv("HF_TOKEN", "hf_x")
    monkeypatch.setattr(hub, "push", lambda *a, **k: real_push(*a, api=api))
    assert _cli(world, monkeypatch, "--push") == 0
    err = capsys.readouterr().err
    assert "WARNING" in err and "was public (published as v1)" in err
    assert api.private is True


def test_make_public_tags_a_repo_already_made_public_in_the_hub_ui():
    from bench.publish import hub

    api = FakeHub(exists=True, private=False)
    res = hub.make_public(REPO, "v1", "tok", api=api)
    assert api.tags == {"v1": "c0"} and res["was_public"] is True


def test_check_writeup_on_undecodable_file_is_a_clean_error(world, monkeypatch, capsys):
    root, cfg = world
    monkeypatch.setattr(pub, "load_publish_config", lambda path=None: cfg)
    (root / "docs").mkdir()
    (root / "docs/writeup.md").write_bytes(b"\xff\xfe bad")
    assert cli.main(["publish", "--check-writeup"]) == 2
    assert "cannot read the write-up" in capsys.readouterr().err


# ------------------------------------------------------------------ card: models, comparisons


def _card_results():
    """A minimal report results dict with the fields the card's newer sections read."""
    ci = {"est": 0.9, "lo": 0.85, "hi": 0.95, "n": 300}

    def model(version, thinking, cost):
        return {
            "status": "ok",
            "accuracy": ci,
            "escalation_recall": ci,
            "clear_rate": ci,
            "cost_per_1k_alerts_usd": {"est": cost},
            "data_checks": {"model_versions": {version: 900}, "thinking_settings": {thinking: 900}},
        }

    return {
        "design": {
            "contestants": ["big", "small", "small_nothink"],
            "grader": "small",
            "kappa_threshold": 0.6,
            "runs": 3,
            "bootstrap": {"ci_level": 0.95, "resamples": 10000},
            "thinking_comparison": ["small", "small_nothink"],
        },
        "dataset": {"cases": 300},
        "models": {
            "big": model("big-1", "default", 11.4357),
            "small": model("small-1", "default", 1.5731),
            "small_nothink": model("small-1", "disabled", 0.5729),
        },
        "pairwise": {
            "status": "ok",
            "pairs": [
                {
                    "a": "small",
                    "b": "small_nothink",
                    "difference": {"est": 0.054444, "lo": 0.027778, "hi": 0.082222, "n": 300},
                },
            ],
        },
        "grader_agreement": {
            "status": "ok",
            "grader_verdict": "reliable",
            "grader_reliable": True,
            "graders": {
                "small": {
                    "kappa": {"est": 0.82, "lo": 0.47, "hi": 1.0},
                    "pairs": 80,
                    "raw_agreement": 0.975,
                }
            },
        },
        "note_quality": {
            "status": "ok",
            "source": "grader",
            "grader": "small",
            "models": {
                m: {"pass_rate": {"est": v, "lo": v - 0.05, "hi": min(1.0, v + 0.03), "n": 100}}
                for m, v in (("big", 0.98), ("small", 0.96), ("small_nothink", 0.74))
            },
        },
    }


def test_card_models_comparison_pass_rates_cents_and_grader_family():
    from bench.publish.card import (
        _grader_family_limit,
        _models_section,
        _results_section,
    )

    r = _card_results()
    models = _models_section(r, {"small-1": "Small v1 release"})
    assert "- `big`: `big-1`" in models
    assert "- `small`: `small-1` (Small v1 release)" in models
    assert (
        "- `small_nothink`: the same model as small (`small-1`), with thinking disabled" in models
    )
    assert "except small_nothink." in models
    res = _results_section(r)
    assert "| $0.57 |" in res and "| $11.44 |" in res and "$0.5729" not in res
    assert "**Thinking comparison** (small − small_nothink" in res
    assert "+5.4 pp, 95% CI +2.8 to +8.2." in res
    assert "on 80 notes is Cohen's κ" in res and "raw agreement 97.5%" in res
    assert "PASS rates on the 300-note graded sample" in res
    assert "small_nothink 74.0%" in res
    family = _grader_family_limit(r)
    assert family and "small, is the same model family as two of the setups" in family


def test_card_links_the_writeup_when_configured():
    from bench.publish.card import render_card

    r = _card_results()
    cfg = {"sample_size": 100, "seed": 1, "stratify_factor": "x", "license": "cc-by-4.0"}
    links = {"repo": "https://r.example", "kybench": "https://k.example"}
    without = render_card(r, [], 300, cfg, links)
    with_link = render_card(r, [], 300, cfg, {**links, "writeup": "https://w.example/w.md"})
    assert "write-up" not in without.split("## Task")[0]
    assert "A plain-English write-up of the results: https://w.example/w.md." in with_link
