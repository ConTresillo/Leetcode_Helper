from pathlib import Path
import shutil

from core.state_manager import StateManager
from core.state import StateDB
from core.persistence import save_state, load_state


TEST_DIR = Path("data")
TEST_FILE = TEST_DIR / "test_state.json"


def reset_fs():
    if TEST_FILE.exists():
        TEST_FILE.unlink()
    if TEST_DIR.exists():
        shutil.rmtree(TEST_DIR)
    TEST_DIR.mkdir(parents=True, exist_ok=True)


def run_phase2_tests():
    print("\n" + "=" * 60)
    print("PHASE 2 — STATE PERSISTENCE TESTS")
    print("=" * 60)

    reset_fs()

    # -------------------------------
    print("\n1. Save initial state")
    m1 = StateManager(StateDB())
    m1.select_topic("arrays")

    save_state(m1.state, TEST_FILE)
    assert TEST_FILE.exists(), "State file should exist after save"
    print("✅ PASS: State saved to disk")

    # -------------------------------
    print("\n2. Load persisted state")
    loaded_state = load_state(TEST_FILE)
    assert loaded_state is not None, "Loaded state should not be None"

    m2 = StateManager(loaded_state)
    assert m2.state.current_topic == "arrays"
    assert m2.state.phase == "lecture"
    print("✅ PASS: State loaded correctly")

    # -------------------------------
    print("\n3. Round-trip integrity")
    assert m2.state.topic_order == ["arrays"]
    assert "arrays" in m2.state.topics
    print("✅ PASS: Topic structure preserved")

    print("\n🎉 PHASE 2 TESTS COMPLETE")


if __name__ == "__main__":
    run_phase2_tests()
