from datetime import datetime
from typing import Optional, List

from state import (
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


# =====================
# State Manager
# =====================

class StateManager:
    def __init__(self, state: Optional[StateDB] = None):
        self.state = state or StateDB()

    # ---------- utilities ----------
    def touch(self) -> None:
        self.state.last_updated = datetime.utcnow()

    # ---------- guards ----------
    def require_topic_selected(self) -> None:
        if not self.state.current_topic:
            raise NoTopicSelectedError("No topic is currently selected")

        if self.state.current_topic not in self.state.topics:
            raise StateError(
                f"Current topic '{self.state.current_topic}' not found in topics"
            )

    def require_phase(self, *allowed_phases: str) -> None:
        if self.state.phase not in allowed_phases:
            raise InvalidPhaseError(
                f"Action not allowed in phase '{self.state.phase}'. "
                f"Expected one of {allowed_phases}"
            )

    def get_current_topic(self) -> TopicState:
        self.require_topic_selected()
        return self.state.topics[self.state.current_topic]

    # =====================
    # Topic navigation
    # =====================

    def select_topic(self, topic_id: TopicID) -> None:
        if topic_id not in self.state.topics:
            self.state.topics[topic_id] = TopicState(topic_id=topic_id)
            if topic_id not in self.state.topic_order:
                self.state.topic_order.append(topic_id)

        self.state.current_topic = topic_id
        self.state.phase = "lecture"

        topic = self.state.topics[topic_id]
        topic.status = "in_progress"

        self.touch()

    # =====================
    # Lecture lifecycle
    # =====================

    def set_proposed_lecture(self, content: str) -> None:
        self.require_phase("lecture")
        topic = self.get_current_topic()

        topic.proposed_lecture = ProposedLecture(content=content)
        self.touch()

    def approve_lecture(self) -> None:
        self.require_phase("lecture")
        topic = self.get_current_topic()

        if not topic.proposed_lecture:
            raise MissingProposalError("No proposed lecture to approve")

        topic.lecture = Lecture(
            content=topic.proposed_lecture.content,
            approved_at=datetime.utcnow(),
        )
        topic.proposed_lecture = None

        self.state.phase = "practice"
        self.touch()

    def reject_lecture(self) -> None:
        self.require_phase("lecture")
        topic = self.get_current_topic()

        # rejection stays in lecture phase
        topic.proposed_lecture = None
        self.touch()

    # =====================
    # Practice lifecycle
    # =====================

    def set_proposed_practice(self, problems: List[str]) -> None:
        self.require_phase("practice")
        topic = self.get_current_topic()

        topic.proposed_practice = ProposedPracticeSet(problems=problems)
        self.touch()

    def approve_practice(self) -> None:
        self.require_phase("practice")
        topic = self.get_current_topic()

        if not topic.proposed_practice:
            raise MissingProposalError("No proposed practice set to approve")

        topic.practice_set = PracticeSet(
            problems=topic.proposed_practice.problems,
            approved_at=datetime.utcnow(),
        )
        topic.proposed_practice = None

        self.state.phase = "attempt"
        self.touch()

    # =====================
    # Completion
    # =====================

    def complete_topic(self) -> None:
        self.require_phase("attempt", "reflection")
        topic = self.get_current_topic()

        topic.status = "completed"

        self.state.completed_topics.append(
            ProgressSnapshot(
                topic_id=topic.topic_id,
                completed_at=datetime.utcnow(),
            )
        )

        self.state.current_topic = None
        self.state.phase = "choose_topic"
        self.touch()