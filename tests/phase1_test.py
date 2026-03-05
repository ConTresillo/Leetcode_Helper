from core.state import StateDB, Attempt
from core.state_manager import (
    StateManager,
    NoTopicSelectedError,
    InvalidPhaseError,
    MissingProposalError,
)


def banner(msg: str):
    print("\n" + "=" * 60)
    print(msg)
    print("=" * 60)


def expect_error(fn, error_type, label):
    try:
        fn()
        print(f"❌ FAIL: {label} (no error raised)")
    except error_type:
        print(f"✅ PASS: {label}")
    except Exception as e:
        print(f"❌ FAIL: {label} (wrong error: {e})")


def expect_ok(fn, label):
    try:
        fn()
        print(f"✅ PASS: {label}")
    except Exception as e:
        print(f"❌ FAIL: {label} ({e})")


def run_phase1_tests():
    banner("PHASE 1 — STATE MANAGER TESTS")

    manager = StateManager(StateDB())

    # -------------------------------
    banner("1. Topic selection")
    manager.state.phase = "choose_topic"

    expect_ok(
        lambda: manager.select_topic("hashing"),
        "Select topic 'hashing'",
    )

    assert manager.state.current_topic == "hashing"
    assert manager.state.phase == "lecture"

    # -------------------------------
    banner("2. Invalid lecture approval")
    expect_error(
        lambda: manager.approve_lecture(),
        MissingProposalError,
        "Approve lecture without proposal",
    )

    # -------------------------------
    banner("3. Lecture lifecycle")
    expect_ok(
        lambda: manager.set_proposed_lecture("Hashing basics"),
        "Set proposed lecture",
    )

    expect_ok(
        lambda: manager.approve_lecture(),
        "Approve lecture",
    )

    assert manager.state.phase == "practice"

    # -------------------------------
    banner("4. Invalid practice before proposal")
    expect_error(
        lambda: manager.approve_practice(),
        MissingProposalError,
        "Approve practice without proposal",
    )

    # -------------------------------
    banner("5. Practice lifecycle")
    expect_ok(
        lambda: manager.set_proposed_practice(["LC-1", "LC-2"]),
        "Set proposed practice",
    )

    expect_ok(
        lambda: manager.approve_practice(),
        "Approve practice",
    )

    assert manager.state.phase == "attempt"

    # -------------------------------
    banner("6. Invalid lecture action in wrong phase")
    expect_error(
        lambda: manager.set_proposed_lecture("Should fail"),
        InvalidPhaseError,
        "Set lecture in attempt phase",
    )

    # -------------------------------
    banner("7. Completion requires reflection + attempts")

    # Move to reflection
    expect_ok(
        lambda: manager.move_to_reflection(),
        "Move to reflection phase",
    )

    # Add at least one attempt (required for completion)
    topic = manager.require_topic_selected()
    topic.attempts.append(
        Attempt(
            problem_id="LC-1",
            code="print('test')",
            notes="Test attempt",
        )
    )

    expect_ok(
        lambda: manager.complete_topic(),
        "Complete topic",
    )

    assert manager.state.current_topic is None
    assert manager.state.phase == "completed"
    assert len(manager.state.completed_topics) == 1

    # -------------------------------
    banner("8. Invalid actions with no topic selected")
    expect_error(
        lambda: manager.set_proposed_lecture("No topic"),
        NoTopicSelectedError,
        "Set lecture with no topic selected",
    )

    banner("PHASE 1 TESTS COMPLETE")


if __name__ == "__main__":
    run_phase1_tests()
