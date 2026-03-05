from pathlib import Path
from structure.structure import StructureTree, StructureNode


class MaterializationError(Exception):
    pass


class TreeMaterializer:
    def __init__(self, root_path: Path):
        self.root_path = root_path

    def materialize(self, tree: StructureTree) -> None:
        root_node = tree.get(tree.root_id)
        self._walk(
            node=root_node,
            tree=tree,
            current_path=self.root_path,
        )

    def _walk(
        self,
        *,
        node: StructureNode,
        tree: StructureTree,
        current_path: Path,
    ) -> None:
        target_path = current_path / node.name

        if node.type == "folder":
            target_path.mkdir(parents=True, exist_ok=True)

            for child_id in node.children_ids:
                child = tree.get(child_id)
                self._walk(
                    node=child,
                    tree=tree,
                    current_path=target_path,
                )

        elif node.type == "file":
            target_path.parent.mkdir(parents=True, exist_ok=True)
            target_path.touch(exist_ok=True)

        else:
            raise MaterializationError(
                f"Unknown node type: {node.type}"
            )
