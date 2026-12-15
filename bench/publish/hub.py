"""Hugging Face Hub operations for `bench publish`.

Two steps the maintainer runs by hand, both needing HF_TOKEN:

``push``
    Ensures the dataset repo exists and is **private**, then uploads exactly the build's
    files (nothing else in the folder) and removes remote files the build no longer makes.
    It never tags. The maintainer's token is fine-grained ("create repos and read/write/manage
    repos created by this token"), so the repo is created by this command with that token
    and never assumed to exist; a repo that exists but was not created by the token is
    refused with a clear message.

``make_public``
    After the maintainer has reviewed the private dataset on the Hub: tags the reviewed main
    commit with the revision tag (v1) and flips the repo to public.

A revision tag is never moved, so a published v1 is never edited: once v1 exists, push and
make_public refuse until the config carries a new tag (v1.1) for the correction.

``api`` is injectable so tests never touch the network; production uses
``huggingface_hub.HfApi(token=...)``.
"""

from __future__ import annotations

import contextlib
from collections.abc import Iterable
from pathlib import Path

HUB = "https://huggingface.co/datasets"


class PublishError(RuntimeError):
    """A refusal or failure the user can act on; the message says what to do."""


def dataset_url(repo_id: str) -> str:
    return f"{HUB}/{repo_id}"


def _api(token: str, api):
    if api is not None:
        return api
    from huggingface_hub import HfApi

    return HfApi(token=token)


def _status(exc: Exception) -> int | None:
    resp = getattr(exc, "response", None)
    return getattr(resp, "status_code", None)


def _errors():
    from huggingface_hub.errors import HfHubHTTPError, RepositoryNotFoundError

    return HfHubHTTPError, RepositoryNotFoundError


def _not_owned(repo_id: str) -> PublishError:
    return PublishError(
        f"{repo_id} already exists but this token cannot manage it: it was not created by "
        "this token (the HF_TOKEN is fine-grained and can only manage repos it created). "
        "Delete or rename that repo on the Hub, or point dataset.repo_id at a new name."
    )


def _wrap(exc: Exception, repo_id: str, action: str) -> PublishError:
    """Turn any Hub or transport failure into a clear PublishError."""
    status = _status(exc)
    if status == 401:
        return PublishError(
            "the Hub rejected HF_TOKEN (invalid, expired or revoked): create a new fine-grained "
            "token that may create repos in your namespace and set HF_TOKEN to it"
        )
    if status in (402, 403):
        return _not_owned(repo_id)
    where = f"HTTP {status}" if status else type(exc).__name__
    return PublishError(
        f"{action} {repo_id} failed ({where}: {str(exc).splitlines()[0][:200]}). Nothing after "
        "this step ran; it is safe to rerun the same command."
    )


def _tags(api, repo_id: str) -> dict[str, str]:
    refs = api.list_repo_refs(repo_id, repo_type="dataset")
    return {t.name: t.target_commit for t in refs.tags}


def _create_private(api, repo_id: str) -> None:
    http_error, _ = _errors()
    try:
        api.create_repo(repo_id, repo_type="dataset", private=True, exist_ok=False)
    except http_error as exc:
        if _status(exc) == 409:  # it exists, yet this token could not see it
            raise _not_owned(repo_id) from exc
        if _status(exc) in (401, 403):
            raise PublishError(
                f"this token may not create {repo_id}: check that the namespace is the token "
                "owner's and that the token has the 'create repos' permission"
            ) from exc
        raise


def _make_private(api, repo_id: str) -> None:
    """Also the write-permission check: a token that did not create the repo is refused here,
    before anything is uploaded."""
    http_error, _ = _errors()
    try:
        api.update_repo_settings(repo_id, repo_type="dataset", private=True)
    except http_error as exc:
        if _status(exc) in (401, 403):
            raise _not_owned(repo_id) from exc
        raise


def push(
    out_dir: Path, files: Iterable[str], repo_id: str, tag: str, token: str, *, api=None
) -> dict:
    try:
        return _push(out_dir, files, repo_id, tag, token, api=api)
    except PublishError:
        raise
    except Exception as exc:  # HfHubHTTPError, httpx transport errors, ...
        raise _wrap(exc, repo_id, "pushing to") from exc


def _push(
    out_dir: Path, files: Iterable[str], repo_id: str, tag: str, token: str, *, api=None
) -> dict:
    """Upload the build to the private dataset repo.

    Returns {'url', 'commit', 'repo', 'was_public', 'earlier_tags'}.

    Checks run before any change on the Hub: an existing repo that already carries the
    revision tag is refused untouched (so a published dataset is never hidden or edited).
    """
    api = _api(token, api)
    http_error, not_found = _errors()
    info = None
    with contextlib.suppress(not_found):  # absent, or private and invisible to this token
        info = api.repo_info(repo_id, repo_type="dataset")
    exists = info is not None
    was_public = exists and not getattr(info, "private", True)
    tags: dict[str, str] = {}
    if exists:
        tags = _tags(api, repo_id)
        if tag in tags:
            raise PublishError(
                f"{repo_id} is already tagged {tag}, and a published revision is never edited "
                f"in place (PRD §5.9). For a correction, set dataset.revision_tag to a new tag "
                f"(e.g. {tag}.1) and add a dated correction note to the card. (If this repo was "
                "not created by this token, the push would be refused for that reason too.) "
                "Nothing was changed."
            )
        _make_private(api, repo_id)
    else:
        _create_private(api, repo_id)
    files = sorted(files)
    try:
        commit = api.upload_folder(
            repo_id=repo_id,
            repo_type="dataset",
            folder_path=str(out_dir),
            allow_patterns=files,  # exactly the build's files, never strays such as .env
            delete_patterns=["*"],  # remove remote files the build no longer makes
            commit_message=f"Namesake {tag}: sample, SOP and data card (private review)",
        )
    except http_error as exc:
        if _status(exc) in (401, 403):
            raise _not_owned(repo_id) from exc
        raise
    return {
        "url": dataset_url(repo_id),
        "commit": getattr(commit, "oid", None),
        "repo": "existing" if exists else "created",
        "was_public": was_public,
        "earlier_tags": sorted(tags),
    }


def make_public(repo_id: str, tag: str, token: str, *, api=None) -> dict:
    """Tag the reviewed main commit and flip the repo to public."""
    try:
        return _make_public(repo_id, tag, token, api=api)
    except PublishError:
        raise
    except Exception as exc:
        raise _wrap(exc, repo_id, "making public") from exc


def _make_public(repo_id: str, tag: str, token: str, *, api=None) -> dict:
    api = _api(token, api)
    http_error, not_found = _errors()
    try:
        info = api.repo_info(repo_id, repo_type="dataset")
    except not_found as exc:
        raise PublishError(
            f"{repo_id} was not found, or this token cannot see it: run `bench publish --push` "
            "first (it creates the private repo)"
        ) from exc
    tags = _tags(api, repo_id)
    head = info.sha
    if not getattr(info, "private", False):
        if tag in tags:
            raise PublishError(f"{repo_id} is already public and tagged {tag}: nothing to do")
        # made public outside this command (e.g. in the Hub UI): still pin the revision
        api.create_tag(repo_id, repo_type="dataset", tag=tag, revision=head, exist_ok=False)
        return {"url": dataset_url(repo_id), "commit": head, "tag": tag, "was_public": True}
    if tag in tags and tags[tag] != head:
        raise PublishError(
            f"{repo_id} already has tag {tag} on another commit; a published revision is never "
            "moved. Set dataset.revision_tag to a new tag for this correction."
        )
    try:
        if tag not in tags:  # tag the exact commit that was reviewed
            api.create_tag(repo_id, repo_type="dataset", tag=tag, revision=head, exist_ok=False)
        api.update_repo_settings(repo_id, repo_type="dataset", private=False)
    except http_error as exc:
        if _status(exc) in (401, 403):
            raise _not_owned(repo_id) from exc
        raise
    return {"url": dataset_url(repo_id), "commit": head, "tag": tag, "was_public": False}
