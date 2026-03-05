import pytest
from pathlib import Path

from structure.content_materializer import (
    ContentMaterializer,
    ApprovalError,
    OverwriteError,
    ActionNotAllowedError,
    MaterializationError,
)
from structure.semantic_resolver import ResolvedIntent


# =====================
# Fixtures
# =====================

@pytest.fixture
def materializer(tmp_path: Path):
    return ContentMaterializer(project_root=tmp_path)


def base_intent(
    *,
    writable=False,
    allowed_actions={"read"},
    required_approvals=set(),
):
    return ResolvedIntent(
        node_id="node-1",
        content_kind="draft",
        expected_format="md",
        writable=writable,
        allowed_actions=allowed_actions,
        required_approvals=required_approvals,
    )


# =====================
# Action gating
# =====================

def test_action_not_allowed(materializer):
    intent = base_intent(
        writable=False,
        allowed_actions={"read"},
    )

    with pytest.raises(ActionNotAllowedError):
        materializer.materialize(
            intent=intent,
            relative_path=Path("a.md"),
            content="hello",
            granted_approvals=set(),
            action="save",
        )


# =====================
# Approval gating
# =====================

def test_missing_required_approval(materializer):
    intent = base_intent(
        writable=True,
        allowed_actions={"save"},
        required_approvals={"human_approval"},
    )

    with pytest.raises(ApprovalError):
        materializer.materialize(
            intent=intent,
            relative_path=Path("a.md"),
            content="hello",
            granted_approvals=set(),
            action="save",
        )


def test_all_required_approvals_present(materializer):
    intent = base_intent(
        writable=True,
        allowed_actions={"save"},
        required_approvals={"human_approval"},
    )

    path = materializer.materialize(
        intent=intent,
        relative_path=Path("a.md"),
        content="hello",
        granted_approvals={"human_approval"},
        action="save",
    )

    assert path.exists()
    assert path.read_text() == "hello"


# =====================
# Overwrite protection
# =====================

def test_overwrite_disallowed_by_default(materializer):
    intent = base_intent(
        writable=True,
        allowed_actions={"save"},
    )

    path = materializer.materialize(
        intent=intent,
        relative_path=Path("a.md"),
        content="first",
        granted_approvals=set(),
        action="save",
    )

    assert path.exists()

    with pytest.raises(OverwriteError):
        materializer.materialize(
            intent=intent,
            relative_path=Path("a.md"),
            content="second",
            granted_approvals=set(),
            action="save",
        )


def test_overwrite_allowed_when_flag_set(materializer):
    intent = base_intent(
        writable=True,
        allowed_actions={"save"},
    )

    materializer.materialize(
        intent=intent,
        relative_path=Path("a.md"),
        content="first",
        granted_approvals=set(),
        action="save",
    )

    path = materializer.materialize(
        intent=intent,
        relative_path=Path("a.md"),
        content="second",
        granted_approvals=set(),
        action="save",
        allow_overwrite=True,
    )

    assert path.read_text() == "second"


# =====================
# Append behavior
# =====================

def test_append_to_existing_file(materializer):
    intent = base_intent(
        writable=True,
        allowed_actions={"append"},
    )

    path = materializer.project_root / "a.md"
    path.write_text("hello")

    materializer.materialize(
        intent=intent,
        relative_path=Path("a.md"),
        content=" world",
        granted_approvals=set(),
        action="append",
    )

    assert path.read_text() == "hello world"


def test_append_to_missing_file_raises(materializer):
    intent = base_intent(
        writable=True,
        allowed_actions={"append"},
    )

    with pytest.raises(MaterializationError):
        materializer.materialize(
            intent=intent,
            relative_path=Path("missing.md"),
            content="boom",
            granted_approvals=set(),
            action="append",
        )


# =====================
# Directory creation
# =====================

def test_parent_directories_are_created(materializer):
    intent = base_intent(
        writable=True,
        allowed_actions={"save"},
    )

    path = materializer.materialize(
        intent=intent,
        relative_path=Path("deep/nested/file.md"),
        content="data",
        granted_approvals=set(),
        action="save",
    )

    assert path.exists()
    assert path.read_text() == "data"


# =====================
# Safety invariants
# =====================

def test_materializer_does_not_mutate_intent(materializer):
    intent = base_intent(
        writable=True,
        allowed_actions={"save"},
    )

    allowed_before = intent.allowed_actions.copy()
    approvals_before = intent.required_approvals.copy()

    materializer.materialize(
        intent=intent,
        relative_path=Path("a.md"),
        content="hello",
        granted_approvals=set(),
        action="save",
    )

    assert intent.allowed_actions == allowed_before
    assert intent.required_approvals == approvals_before
