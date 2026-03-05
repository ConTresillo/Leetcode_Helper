"""
Phase 3A — Structure Tree + Metadata Validation Tests

Covers:
- node creation
- parent / child / sibling navigation
- deep nesting
- lookup correctness
- metadata invariants
- validation failures
"""

from structure.structure import StructureBuilder, NodeMetadata
from structure.structure_validator import StructureValidator, StructureValidationError


def banner(msg: str):
    print("\n" + "=" * 60)
    print(msg)
    print("=" * 60)


def assert_true(cond, msg):
    if cond:
        print(f"✅ PASS: {msg}")
    else:
        print(f"❌ FAIL: {msg}")
        raise AssertionError(msg)


def assert_raises(fn, msg):
    try:
        fn()
    except StructureValidationError:
        print(f"✅ PASS: {msg}")
        return
    print(f"❌ FAIL: {msg}")
    raise AssertionError(msg)


def run_tests():
    banner("PHASE 3A — STRUCTURE + METADATA TESTS")

    validator = StructureValidator()

    # -----------------------------
    banner("1. Basic tree creation")
    b = StructureBuilder()

    root = b.folder(name="root")
    topics = b.folder(name="topics", parent_id=root)
    arrays = b.folder(name="arrays", parent_id=topics)
    stacks = b.folder(name="stacks", parent_id=topics)

    b.file(
        name="lecture.md",
        parent_id=arrays,
        metadata=NodeMetadata(
            role="reference",
            topic_id="arrays",
            writable=True,
        ),
    )

    b.file(
        name="practice.md",
        parent_id=arrays,
        metadata=NodeMetadata(
            role="task",
            topic_id="arrays",
            writable=True,
        ),
    )

    tree = b.build(root_id=root)
    validator.validate(tree)

    assert_true(tree.root_id == root, "Root ID is correct")
    assert_true(len(tree.nodes) == 6, "All nodes registered")

    # -----------------------------
    banner("2. Parent navigation")
    parent = tree.parent(arrays)
    assert_true(parent.name == "topics", "Parent of arrays is topics")

    # -----------------------------
    banner("3. Child navigation")
    children = tree.children(arrays)
    child_names = {c.name for c in children}

    assert_true("lecture.md" in child_names, "arrays has lecture.md")
    assert_true("practice.md" in child_names, "arrays has practice.md")

    # -----------------------------
    banner("4. Sibling navigation")
    siblings = tree.siblings(arrays)
    sibling_names = {s.name for s in siblings}

    assert_true("stacks" in sibling_names, "arrays sibling includes stacks")
    assert_true("arrays" not in sibling_names, "arrays not included as its own sibling")

    # -----------------------------
    banner("5. Deep nesting stress")
    current = arrays
    depth = 25

    for i in range(depth):
        current = b.folder(name=f"level_{i}", parent_id=current)

    deep_tree = b.build(root_id=root)
    validator.validate(deep_tree)

    node_id = current
    for i in reversed(range(depth)):
        parent = deep_tree.parent(node_id)
        assert_true(parent is not None, f"Parent exists at depth {i}")
        node_id = parent.node_id

    # -----------------------------
    banner("6. Lookup integrity")
    for node_id, node in tree.nodes.items():
        fetched = tree.get(node_id)
        assert_true(fetched is node, f"Lookup works for node {node.name}")

    # -----------------------------
    banner("7. Root edge cases")
    assert_true(tree.parent(root) is None, "Root has no parent")
    assert_true(tree.siblings(root) == [], "Root has no siblings")

    # -----------------------------
    banner("8. Invalid metadata — writable directory")
    def bad_writable_dir():
        b2 = StructureBuilder()
        r = b2.folder(
            name="root",
            metadata=NodeMetadata(writable=True),
        )
        t = b2.build(root_id=r)
        validator.validate(t)

    assert_raises(bad_writable_dir, "Writable directory is rejected")

    # -----------------------------
    banner("9. Invalid metadata — writable file without role")
    def bad_writable_file():
        b3 = StructureBuilder()
        r = b3.folder(name="root")
        b3.file(
            name="oops.md",
            parent_id=r,
            metadata=NodeMetadata(writable=True),
        )
        t = b3.build(root_id=r)
        validator.validate(t)

    assert_raises(bad_writable_file, "Writable file without role is rejected")

    # -----------------------------
    banner("10. Invalid metadata — directory with role")
    def bad_role_dir():
        b4 = StructureBuilder()
        r = b4.folder(
            name="root",
            metadata=NodeMetadata(role="reference"),
        )
        t = b4.build(root_id=r)
        validator.validate(t)

    assert_raises(bad_role_dir, "Directory with role is rejected")

    banner("PHASE 3A TESTS COMPLETE")


if __name__ == "__main__":
    run_tests()
