# core/state_manager.py
from datetime import datetime
from typing import Optional, List
from core.state import Attempt

from core.state import (
    StateDB,
    TopicState,
    TopicID,
    ProposedLecture,
    Lecture,
    ProposedPracticeSet,
    PracticeSet,
    ProgressSnapshot,
)

# =====================
# Custom State Errors
# =====================

class StateError(Exception):
    pass


class NoTopicSelectedError(StateError):
    pass


class InvalidPhaseError(StateError):
    pass


class MissingProposalError(StateError):
    pass


class CompletionNotAllowedError(StateError):
    pass


# =====================
# State Manager
# =====================

class StateManager:
    """
    SINGLE AUTHORITY FOR DOMAIN STATE MUTATION

    Invariants:
    - All mutations go through this class
    - Phase transitions are explicit and guarded
    - Completed topics cannot be reopened
    - Proposals cannot be overwritten without rejection
    - Completion is idempotent
    """

    def __init__(self, state: Optional[StateDB] = None):
        self.state = state or StateDB()

    # -----------------
    # Utilities
    # -----------------

    def touch(self) -> None:
        self.state.last_updated = datetime.utcnow()

    # -----------------
    # Guards
    # -----------------

    def require_phase(self, *allowed: str) -> None:
        if self.state.phase not in allowed:
            raise InvalidPhaseError(
                f"Action not allowed in phase '{self.state.phase}'. "
                f"Expected one of {allowed}"
            )

    def require_topic_selected(self) -> TopicState:
        topic_id = self.state.current_topic
        if not topic_id:
            raise NoTopicSelectedError("No topic is currently selected")

        if topic_id not in self.state.topics:
            raise StateError(
                f"Current topic '{topic_id}' not found in topics"
            )

        return self.state.topics[topic_id]

    # -----------------
    # Topic navigation
    # -----------------

    def select_topic(self, topic_id: TopicID) -> None:
        self.require_phase("choose_topic")

        topic = self.state.topics.get(topic_id)

        # Prevent reopening completed topics
        if topic and topic.status == "completed":
            raise StateError("Cannot reopen a completed topic")

        if topic is None:
            topic = TopicState(topic_id=topic_id)
            self.state.topics[topic_id] = topic
            self.state.topic_order.append(topic_id)

        self.state.current_topic = topic_id
        self.state.phase = "lecture"
        topic.status = "in_progress"

        self.touch()

    # -----------------
    # Lecture lifecycle
    # -----------------

    def set_proposed_lecture(self, content: str) -> None:
        self.require_phase("lecture")
        topic = self.require_topic_selected()

        if topic.proposed_lecture is not None:
            raise StateError(
                "Lecture proposal already exists. Reject first."
            )

        topic.proposed_lecture = ProposedLecture(content=content)
        self.touch()

    def approve_lecture(self) -> None:
        self.require_phase("lecture")
        topic = self.require_topic_selected()

        if not topic.proposed_lecture:
            raise MissingProposalError(
                "No proposed lecture to approve"
            )

        topic.lecture = Lecture(
            content=topic.proposed_lecture.content,
            approved_at=datetime.utcnow(),
        )
        topic.proposed_lecture = None

        self.state.phase = "practice"
        self.touch()

    def reject_lecture(self) -> None:
        self.require_phase("lecture")
        topic = self.require_topic_selected()

        topic.proposed_lecture = None
        self.touch()

    # -----------------
    # Practice lifecycle
    # -----------------

    def set_proposed_practice(self, problems: List[str]) -> None:
        self.require_phase("practice")
        topic = self.require_topic_selected()

        if topic.proposed_practice is not None:
            raise StateError(
                "Practice proposal already exists. Reject first."
            )

        topic.proposed_practice = ProposedPracticeSet(
            problems=problems
        )
        self.touch()

    def approve_practice(self) -> None:
        self.require_phase("practice")
        topic = self.require_topic_selected()

        if not topic.proposed_practice:
            raise MissingProposalError(
                "No proposed practice set to approve"
            )

        topic.practice_set = PracticeSet(
            problems=topic.proposed_practice.problems,
            approved_at=datetime.utcnow(),
        )
        topic.proposed_practice = None

        self.state.phase = "attempt"
        self.touch()

    def reject_practice(self) -> None:
        self.require_phase("practice")
        topic = self.require_topic_selected()

        topic.proposed_practice = None
        self.touch()

    # -----------------
    # Reflection transition
    # -----------------

    def move_to_reflection(self) -> None:
        self.require_phase("attempt")

        topic = self.require_topic_selected()

        if not topic.attempts:
            raise StateError(
                "Cannot move to reflection without at least one attempt."
            )

        self.state.phase = "reflection"
        self.touch()

    # -----------------
    # Completion rules
    # -----------------

    def can_complete_topic(self) -> bool:
        """
        Explicit, testable completion constraints.
        Completion is allowed ONLY in reflection phase.
        """
        if self.state.phase != "reflection":
            return False

        topic = self.require_topic_selected()

        if topic.lecture is None:
            return False

        if topic.practice_set is None:
            return False

        if not topic.attempts:
            return False

        return True

    # -----------------
    # Completion
    # -----------------

    def add_attempt(self, problem_id: str, code: str, notes: str | None = None):
        self.require_phase("attempt")
        topic = self.require_topic_selected()

        topic.attempts.append(
            Attempt(
                problem_id=problem_id,
                code=code,
                notes=notes,
            )
        )

        self.touch()

    def complete_topic(self) -> None:
        self.require_phase("reflection")

        topic = self.require_topic_selected()

        # Prevent double completion
        if topic.status == "completed":
            raise StateError("Topic already completed")

        if not self.can_complete_topic():
            raise CompletionNotAllowedError(
                "Topic cannot be completed: missing required work"
            )

        # Mark topic completed
        topic.status = "completed"

        # Record completion snapshot
        self.state.completed_topics.append(
            ProgressSnapshot(
                topic_id=topic.topic_id,
                completed_at=datetime.utcnow(),
            )
        )

        # Clear current topic
        self.state.current_topic = None

        # -------------------------------------------------
        # Global curriculum completion check
        # -------------------------------------------------
        if len(self.state.completed_topics) == len(self.state.topics):
            self.state.phase = "completed"
        else:
            self.state.phase = "choose_topic"

        # -----------------------------
        # Invariant safety assertions
        # -----------------------------
        if self.state.phase == "completed":
            assert all(
                t.status == "completed"
                for t in self.state.topics.values()
            )

        assert topic.status == "completed"
        assert self.state.current_topic is None

        self.touch()

