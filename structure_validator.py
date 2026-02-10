from typing import Set
from structure import StructureTree, StructureNode


class StructureValidationError(Exception):
    pass


class StructureValidator:
    def validate(self, tree: StructureTree) -> None:
        if tree.root_id not in tree.nodes:
            raise StructureValidationError("Root node does not exist")

        root = tree.nodes[tree.root_id]

        if root.parent_id is not None:
            raise StructureValidationError("Root node must not have a parent")

        visited: Set[str] = set()
        self._dfs(tree, tree.root_id, visited, path=set())

        # orphan check
        unreachable = set(tree.nodes.keys()) - visited
        if unreachable:
            raise StructureValidationError(
                f"Unreachable nodes detected: {unreachable}"
            )

    def _dfs(
        self,
        tree: StructureTree,
        node_id: str,
        visited: Set[str],
        path: Set[str],
    ) -> None:
        if node_id in path:
            raise StructureValidationError(
                f"Cycle detected at node {node_id}"
            )

        node = tree.nodes[node_id]

        # ---------- structural rules ----------
        if node.type == "file" and node.children_ids:
            raise StructureValidationError(
                f"File node '{node.name}' cannot have children"
            )

        # ---------- metadata rules ----------
        metadata = node.metadata

        # Directories must not declare content roles
        if node.type == "folder" and metadata.role is not None:
            raise StructureValidationError(
                f"Folder '{node.name}' must not declare role '{metadata.role}'"
            )

        # Writable nodes must be files
        if metadata.writable and node.type != "file":
            raise StructureValidationError(
                f"Only file nodes can be writable: '{node.name}'"
            )

        # Writable files must declare a role
        if metadata.writable and metadata.role is None:
            raise StructureValidationError(
                f"Writable file '{node.name}' must declare a role"
            )

        # Topic-bound content must be files
        if metadata.topic_id is not None and node.type != "file":
            raise StructureValidationError(
                f"Topic-bound node '{node.name}' must be a file"
            )

        visited.add(node_id)
        path.add(node_id)

        seen_children: Set[str] = set()

        for child_id in node.children_ids:
            if child_id not in tree.nodes:
                raise StructureValidationError(
                    f"Node '{node.name}' references missing child {child_id}"
                )

            if child_id in seen_children:
                raise StructureValidationError(
                    f"Duplicate child reference {child_id} under '{node.name}'"
                )

            seen_children.add(child_id)

            child = tree.nodes[child_id]

            if child.parent_id != node_id:
                raise StructureValidationError(
                    f"Parent mismatch: '{child.name}' parent is "
                    f"{child.parent_id}, expected {node_id}"
                )

            self._dfs(tree, child_id, visited, path)

        path.remove(node_id)
