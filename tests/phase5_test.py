"""
Phase 5 — Manual CLI Test Harness (UPDATED)

Purpose:
- Test human-in-the-loop flow with real keyboard input
- Enforce completion constraints
- Add attempts before allowing completion
- No LangGraph
- No filesystem writes
- No persistence
- No LLM calls (proposals are seeded manually)
"""

from core.state import StateDB, Attempt
from core.state_manager import StateManager
from cli.cli import run_cli


def seed_state(manager: StateManager):
    """
    Manually seed proposals in a LEGAL order.
    """

    print("\n[SEED] Selecting topic: arrays")
    manager.select_topic("arrays")

    print("[SEED] Injecting proposed lecture")
    manager.set_proposed_lecture(
        "This is a TEST lecture on arrays.\n"
        "- What arrays are\n"
        "- Indexing basics\n"
        "- Common mistakes"
    )

    print("[SEED] Auto-approving lecture (test only)")
    manager.approve_lecture()

    print("[SEED] Injecting proposed practice set")
    manager.set_proposed_practice(
        [
            "Reverse an array",
            "Find maximum element",
            "Check if array is sorted",
        ]
    )

    print("[SEED] Auto-approving practice (test only)")
    manager.approve_practice()

    print("[SEED] Injecting at least ONE attempt (required for completion)")
    topic = manager.get_current_topic()
    topic.attempts.append(
        Attempt(
            problem_id="Reverse an array",
            code="def reverse(arr): return arr[::-1]",
            notes="Test attempt"
        )
    )


def main():
    print("\n" + "=" * 70)
    print("PHASE 5 — MANUAL CLI TEST")
    print("=" * 70)

    # fresh state
    state = StateDB()
    manager = StateManager(state)

    # start at topic chooser
    manager.state.phase = "choose_topic"

    # seed legal data
    seed_state(manager)

    # hand control to human
    print("\n[ENTERING CLI — YOUR INPUT CONTROLS EVERYTHING]\n")
    run_cli(manager)

    # final snapshot
    print("\n" + "=" * 70)
    print("FINAL STATE SNAPSHOT")
    print("=" * 70)
    print(manager.state.model_dump())


if __name__ == "__main__":
    main()
