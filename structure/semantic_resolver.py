from typing import Literal, Set
from pydantic import BaseModel

from structure.structure import StructureNode

# =====================
# Types
# =====================

ContentKind = Literal[
    "lecture",
    "practice",
    "draft",
    "index",
    "reference",
    "none",
]

Action = Literal[
    "read",
    "generate",
    "save",
    "append",
]

FileFormat = Literal[
    "md",
    "json",
    "text",
    "none",
]

# =====================
# Resolved Intent
# =====================

class ResolvedIntent(BaseModel):
    """
    Pure semantic interpretation of a StructureNode.

    NO side effects.
    NO filesystem access.
    NO state access.
    """

    node_id: str

    # semantic meaning
    content_kind: ContentKind
    expected_format: FileFormat

    # permissions
    writable: bool
    allowed_actions: Set[Action]

    # control / gating
    required_approvals: Set[str]


# =====================
# Resolver
# =====================

def resolve_intent(node: StructureNode) -> ResolvedIntent:
    """
    Resolve semantic intent from a single StructureNode.

    This function is PURE:
    - No filesystem
    - No StateDB
    - No human interaction
    """

    metadata = node.metadata

    # ---------- defaults ----------
    content_kind: ContentKind = "none"
    expected_format: FileFormat = "none"
    writable: bool = False
    allowed_actions: Set[Action] = {"read"}
    required_approvals: Set[str] = set()

    # ---------- folder nodes ----------
    if node.type == "folder":
        return ResolvedIntent(
            node_id=node.node_id,
            content_kind="none",
            expected_format="none",
            writable=False,
            allowed_actions={"read"},
            required_approvals=set(),
        )

    # ---------- role → content kind ----------
    if metadata.role == "reference":
        content_kind = "reference"
    elif metadata.role == "task":
        content_kind = "practice"
    elif metadata.role == "user_log":
        content_kind = "draft"
    else:
        content_kind = "none"

    # ---------- content kind → format ----------
    if content_kind != "none":
        expected_format = "md"

    # ---------- writability ----------
    writable = metadata.writable
    if writable:
        allowed_actions = {"generate", "save"}
        required_approvals.add("human_approval")

    # ---------- topic binding ----------
    if metadata.topic_id is not None:
        required_approvals.add("topic_selected")

    return ResolvedIntent(
        node_id=node.node_id,
        content_kind=content_kind,
        expected_format=expected_format,
        writable=writable,
        allowed_actions=allowed_actions,
        required_approvals=required_approvals,
    )
