from typing import Dict, List, Optional, Literal
from pydantic import BaseModel, ConfigDict
from uuid import uuid4

# =====================
# Types
# =====================

NodeType = Literal["folder", "file"]


def new_id() -> str:
    return uuid4().hex


# =====================
# Metadata
# =====================

class NodeMetadata(BaseModel):
    role: Optional[Literal["reference", "task", "user_log"]] = None
    topic_id: Optional[str] = None
    scope: Optional[str] = None
    writable: bool = False


# =====================
# Core Node (NON-PYDANTIC)
# =====================

class StructureNode:
    def __init__(
        self,
        *,
        node_id: Optional[str] = None,
        name: str,
        node_type: NodeType,
        parent_id: Optional[str] = None,
        metadata: Optional[NodeMetadata] = None,
    ):
        self.node_id: str = node_id or new_id()
        self.name: str = name
        self.type: NodeType = node_type
        self.parent_id: Optional[str] = parent_id
        self.children_ids: List[str] = []
        self.metadata: NodeMetadata = metadata or NodeMetadata()


# =====================
# Tree (PYDANTIC WRAPPER)
# =====================

class StructureTree(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    root_id: str
    nodes: Dict[str, StructureNode]

    # ---------- lookup ----------
    def get(self, node_id: str) -> StructureNode:
        return self.nodes[node_id]

    # ---------- navigation ----------
    def parent(self, node_id: str) -> Optional[StructureNode]:
        pid = self.nodes[node_id].parent_id
        return self.nodes.get(pid) if pid else None

    def children(self, node_id: str) -> List[StructureNode]:
        return [self.nodes[cid] for cid in self.nodes[node_id].children_ids]

    def siblings(self, node_id: str) -> List[StructureNode]:
        parent = self.parent(node_id)
        if not parent:
            return []
        return [
            self.nodes[cid]
            for cid in parent.children_ids
            if cid != node_id
        ]


# =====================
# Builder
# =====================

class StructureBuilder:
    def __init__(self):
        self.nodes: Dict[str, StructureNode] = {}

    def folder(
        self,
        *,
        name: str,
        parent_id: Optional[str] = None,
        metadata: Optional[NodeMetadata] = None,
    ) -> str:
        node = StructureNode(
            name=name,
            node_type="folder",
            parent_id=parent_id,
            metadata=metadata,
        )
        self.nodes[node.node_id] = node

        if parent_id:
            self.nodes[parent_id].children_ids.append(node.node_id)

        return node.node_id

    def file(
        self,
        *,
        name: str,
        parent_id: str,
        metadata: Optional[NodeMetadata] = None,
    ) -> str:
        node = StructureNode(
            name=name,
            node_type="file",
            parent_id=parent_id,
            metadata=metadata,
        )
        self.nodes[node.node_id] = node
        self.nodes[parent_id].children_ids.append(node.node_id)
        return node.node_id

    def build(self, *, root_id: str) -> StructureTree:
        return StructureTree(root_id=root_id, nodes=self.nodes)
