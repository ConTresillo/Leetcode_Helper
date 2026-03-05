from typing import Optional, List, Dict, Literal
from pydantic import BaseModel, Field
from datetime import datetime

# =====================
# Type Aliases
# =====================

TopicID = str
ProblemID = str

Phase = Literal[
    "init",
    "choose_topic",
    "lecture",
    "practice",
    "attempt",
    "reflection",
    "completed",
]

TopicStatus = Literal[
    "not_started",
    "in_progress",
    "completed",
]

# =====================
# Attempts
# =====================

class Attempt(BaseModel):
    problem_id: ProblemID
    code: str
    notes: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


# =====================
# Proposed (Ephemeral)
# =====================

class ProposedLecture(BaseModel):
    content: str
    generated_at: datetime = Field(default_factory=datetime.utcnow)


class ProposedPracticeSet(BaseModel):
    problems: List[ProblemID]
    generated_at: datetime = Field(default_factory=datetime.utcnow)


# =====================
# Materialized (Durable)
# =====================

class Lecture(BaseModel):
    content: str
    approved_at: datetime


class PracticeSet(BaseModel):
    problems: List[ProblemID]
    approved_at: datetime


class ProgressSnapshot(BaseModel):
    topic_id: TopicID
    completed_at: datetime


# =====================
# Per-Topic State
# =====================

class TopicState(BaseModel):
    """
    Invariants enforced by StateManager:

    - If status == "completed":
        - lecture must not be None
        - practice_set must not be None
        - attempts must not be empty

    - If status == "in_progress":
        - phase must NOT be "choose_topic"
    """

    topic_id: TopicID

    # lifecycle
    status: TopicStatus = "not_started"

    # lecture
    lecture: Optional[Lecture] = None
    proposed_lecture: Optional[ProposedLecture] = None

    # practice
    practice_set: Optional[PracticeSet] = None
    proposed_practice: Optional[ProposedPracticeSet] = None

    # attempts
    attempts: List[Attempt] = Field(default_factory=list)


# =====================
# Global State (StateDB)
# =====================

class StateDB(BaseModel):
    """
    Global invariants (enforced by StateManager):

    - If phase != "choose_topic":
        - current_topic must not be None

    - If phase == "choose_topic":
        - current_topic must be None

    - If phase == "completed":
        - All topics must have status == "completed"
    """

    # navigation
    current_topic: Optional[TopicID] = None
    topic_order: List[TopicID] = Field(default_factory=list)
    phase: Phase = "init"

    # curriculum
    topics: Dict[TopicID, TopicState] = Field(default_factory=dict)

    # progress
    completed_topics: List[ProgressSnapshot] = Field(default_factory=list)

    # metadata
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_updated: datetime = Field(default_factory=datetime.utcnow)
