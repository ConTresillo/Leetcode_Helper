import pytest

from structure.structure import StructureNode, NodeMetadata
from structure.semantic_resolver import resolve_intent


# =====================
# Helpers
# =====================

def make_file_node(
    *,
    name="test.md",
    role=None,
    topic_id=None,
    writable=False,
):
    return StructureNode(
        name=name,
        node_type="file",
        metadata=NodeMetadata(
            role=role,
            topic_id=topic_id,
            writable=writable,
        ),
    )


def make_folder_node(name="folder"):
    return StructureNode(
        name=name,
        node_type="folder",
    )


# =====================
# Folder behavior
# =====================

def test_folder_node_is_inert():
    node = make_folder_node()

    intent = resolve_intent(node)

    assert intent.content_kind == "none"
    assert intent.writable is False
    assert intent.allowed_actions == {"read"}
    assert intent.expected_format == "none"
    assert intent.required_approvals == set()


# =====================
# Role → content kind
# =====================

@pytest.mark.parametrize(
    "role, expected_kind",
    [
        ("reference", "reference"),
        ("task", "practice"),
        ("user_log", "draft"),
        (None, "none"),
    ],
)
def test_role_maps_to_content_kind(role, expected_kind):
    node = make_file_node(role=role)

    intent = resolve_intent(node)

    assert intent.content_kind == expected_kind


def test_content_kind_implies_markdown_format():
    node = make_file_node(role="reference")

    intent = resolve_intent(node)

    assert intent.expected_format == "md"


def test_none_content_has_no_format():
    node = make_file_node(role=None)

    intent = resolve_intent(node)

    assert intent.expected_format == "none"


# =====================
# Writable behavior
# =====================

def test_non_writable_file_is_read_only():
    node = make_file_node(writable=False)

    intent = resolve_intent(node)

    assert intent.writable is False
    assert intent.allowed_actions == {"read"}
    assert "human_approval" not in intent.required_approvals


def test_writable_file_requires_human_approval():
    node = make_file_node(
        role="user_log",
        writable=True,
    )

    intent = resolve_intent(node)

    assert intent.writable is True
    assert intent.allowed_actions == {"generate", "save"}
    assert "human_approval" in intent.required_approvals


# =====================
# Topic binding
# =====================

def test_topic_bound_file_requires_topic_selected():
    node = make_file_node(
        role="task",
        topic_id="arrays",
    )

    intent = resolve_intent(node)

    assert "topic_selected" in intent.required_approvals


def test_topic_unbound_file_does_not_require_topic():
    node = make_file_node(
        role="reference",
        topic_id=None,
    )

    intent = resolve_intent(node)

    assert "topic_selected" not in intent.required_approvals


# =====================
# Combined constraints
# =====================

def test_writable_and_topic_bound_requires_both_approvals():
    node = make_file_node(
        role="user_log",
        topic_id="arrays",
        writable=True,
    )

    intent = resolve_intent(node)

    assert intent.required_approvals == {
        "human_approval",
        "topic_selected",
    }


# =====================
# Purity / safety checks
# =====================

def test_resolver_does_not_mutate_node():
    node = make_file_node(role="reference", writable=True)

    original_role = node.metadata.role
    original_writable = node.metadata.writable

    resolve_intent(node)

    assert node.metadata.role == original_role
    assert node.metadata.writable == original_writable
