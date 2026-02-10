from pathlib import Path
from typing import Set

from semantic_resolver import ResolvedIntent


# =====================
# Errors
# =====================

class MaterializationError(Exception):
    pass


class ApprovalError(MaterializationError):
    pass


class OverwriteError(MaterializationError):
    pass


class ActionNotAllowedError(MaterializationError):
    pass


# =====================
# Content Materializer
# =====================

class ContentMaterializer:
    """
    Phase 3D: Intent → Side Effects

    This class:
    - performs filesystem writes
    - enforces approval gates
    - enforces overwrite rules
    - NEVER interprets metadata
    """

    def __init__(self, *, project_root: Path):
        self.project_root = project_root

    # ---------------------
    # Public API
    # ---------------------

    def materialize(
        self,
        *,
        intent: ResolvedIntent,
        relative_path: Path,
        content: str,
        granted_approvals: Set[str],
        action: str,
        allow_overwrite: bool = False,
    ) -> Path:
        """
        Execute a single materialization action.

        Parameters:
        - intent: ResolvedIntent (from Phase 3C)
        - relative_path: path relative to project root
        - content: text to write
        - granted_approvals: approvals provided by system / human layer
        - action: "generate" | "save" | "append"
        """

        self._check_action_allowed(intent, action)
        self._check_approvals(intent, granted_approvals)

        target_path = self.project_root / relative_path

        if action in {"generate", "save"}:
            self._write_file(
                path=target_path,
                content=content,
                allow_overwrite=allow_overwrite,
            )

        elif action == "append":
            self._append_file(
                path=target_path,
                content=content,
            )

        else:
            raise ActionNotAllowedError(f"Unknown action: {action}")

        return target_path

    # ---------------------
    # Guards
    # ---------------------

    def _check_action_allowed(
        self,
        intent: ResolvedIntent,
        action: str,
    ) -> None:
        if action not in intent.allowed_actions:
            raise ActionNotAllowedError(
                f"Action '{action}' not allowed for node {intent.node_id}. "
                f"Allowed: {intent.allowed_actions}"
            )

    def _check_approvals(
        self,
        intent: ResolvedIntent,
        granted: Set[str],
    ) -> None:
        missing = intent.required_approvals - granted
        if missing:
            raise ApprovalError(
                f"Missing required approvals: {missing}"
            )

    # ---------------------
    # Filesystem actions
    # ---------------------

    def _write_file(
        self,
        *,
        path: Path,
        content: str,
        allow_overwrite: bool,
    ) -> None:
        if path.exists() and not allow_overwrite:
            raise OverwriteError(
                f"Refusing to overwrite existing file: {path}"
            )

        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def _append_file(
        self,
        *,
        path: Path,
        content: str,
    ) -> None:
        if not path.exists():
            raise MaterializationError(
                f"Cannot append to non-existent file: {path}"
            )

        with path.open("a", encoding="utf-8") as f:
            f.write(content)
