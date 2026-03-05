from pathlib import Path
import shutil

from structure.structure import StructureBuilder
from structure.materialize import TreeMaterializer
from structure.structure_validator import StructureValidator, StructureValidationError


TEST_ROOT = Path("phase3B_test_output")


def reset_fs():
    if TEST_ROOT.exists():
        shutil.rmtree(TEST_ROOT)
    TEST_ROOT.mkdir(parents=True, exist_ok=True)


def expect_ok(fn, label):
    try:
        fn()
        print(f"✅ PASS: {label}")
    except Exception as e:
        print(f"❌ FAIL: {label} -> {e}")
        raise


def expect_fail(fn, label):
    try:
        fn()
        print(f"❌ FAIL: {label} (expected failure)")
        raise AssertionError(label)
    except StructureValidationError:
        print(f"✅ PASS: {label}")


# -----------------------------
# GOOD CASES
# -----------------------------

def good_simple():
    b = StructureBuilder()
    root = b.folder(name="workspace")
    topics = b.folder(name="topics", parent_id=root)
    arrays = b.folder(name="arrays", parent_id=topics)

    b.file(name="lecture.md", parent_id=arrays)
    b.file(name="practice.md", parent_id=arrays)

    tree = b.build(root_id=root)

    StructureValidator().validate(tree)
    TreeMaterializer(TEST_ROOT).materialize(tree)


def good_multiple_topics():
    b = StructureBuilder()
    root = b.folder(name="workspace")
    topics = b.folder(name="topics", parent_id=root)

    a = b.folder(name="arrays", parent_id=topics)
    b.file(name="lecture.md", parent_id=a)

    s = b.folder(name="stacks", parent_id=topics)
    b.file(name="lecture.md", parent_id=s)
    b.file(name="practice.md", parent_id=s)

    tree = b.build(root_id=root)

    StructureValidator().validate(tree)
    TreeMaterializer(TEST_ROOT).materialize(tree)


def good_deep_nesting():
    b = StructureBuilder()
    root = b.folder(name="workspace")
    cur = root

    for i in range(20):
        cur = b.folder(name=f"level_{i}", parent_id=cur)

    b.file(name="final.txt", parent_id=cur)

    tree = b.build(root_id=root)

    StructureValidator().validate(tree)
    TreeMaterializer(TEST_ROOT).materialize(tree)


# -----------------------------
# BAD CASES
# -----------------------------

def bad_file_with_children():
    b = StructureBuilder()
    root = b.folder(name="root")
    f = b.file(name="file.txt", parent_id=root)
    b.folder(name="illegal", parent_id=f)  # invalid

    tree = b.build(root_id=root)
    StructureValidator().validate(tree)


def bad_cycle():
    b = StructureBuilder()
    root = b.folder(name="root")
    a = b.folder(name="a", parent_id=root)

    # force cycle
    b.nodes[root].parent_id = a

    tree = b.build(root_id=root)
    StructureValidator().validate(tree)


def bad_orphan():
    b = StructureBuilder()
    root = b.folder(name="root")
    b.folder(name="orphan")  # not connected

    tree = b.build(root_id=root)
    StructureValidator().validate(tree)


def bad_parent_mismatch():
    b = StructureBuilder()
    root = b.folder(name="root")
    a = b.folder(name="a", parent_id=root)

    # corrupt parent reference
    b.nodes[a].parent_id = None

    tree = b.build(root_id=root)
    StructureValidator().validate(tree)


# -----------------------------
# RUNNER
# -----------------------------

def run_all():
    reset_fs()

    print("\n--- GOOD CASES ---")
    expect_ok(good_simple, "simple structure")
    expect_ok(good_multiple_topics, "multiple topics")
    expect_ok(good_deep_nesting, "deep nesting")

    print("\n--- BAD CASES ---")
    expect_fail(bad_file_with_children, "file has children")
    expect_fail(bad_cycle, "cycle detected")
    expect_fail(bad_orphan, "orphan node detected")
    expect_fail(bad_parent_mismatch, "parent mismatch detected")

    print("\n🎉 PHASE 3B ALL TESTS PASSED")


if __name__ == "__main__":
    run_all()
