import os
from dotenv import load_dotenv

from llm.llm_client import LLMClient
from llm.lecture_generator import LectureGenerator
from llm.practice_generator import PracticeGenerator
from llm.summary_generator import SummaryGenerator


# =====================
# Environment setup
# =====================

load_dotenv(override=True)

api_key = os.getenv("GROQ_API_KEY")
assert api_key, "GROQ_API_KEY not found in environment"


# =====================
# LLM client (rate-limited)
# =====================

llm = LLMClient(
    api_key=api_key,
    model="llama-3.1-8b-instant",
    temperature=0.3,
    min_interval_sec=1.0,   # 👈 enforced sleep between calls
)


# =====================
# Phase 4: Lecture proposal
# =====================

lecture_gen = LectureGenerator(llm)

print("\n=== GENERATING LECTURE ===\n")
lecture = lecture_gen.generate(topic="Arrays")

print(lecture)


# =====================
# Phase 4: Practice proposal
# =====================

practice_gen = PracticeGenerator(llm)

print("\n=== GENERATING PRACTICE SET ===\n")
practice = practice_gen.generate(topic="Arrays")

for p in practice:
    print("-", p)


# =====================
# Phase 4: Summary proposal
# =====================

summary_gen = SummaryGenerator(llm)

print("\n=== GENERATING SUMMARY ===\n")
summary = summary_gen.generate(
    drafts=[
        "I kept getting index out of bounds errors.",
        "Finally understood how array indexing works.",
        "Need more practice with edge cases.",
    ]
)

print(summary)


# =====================
# Explicit non-actions (by design)
# =====================

# ❌ No StateManager calls
# ❌ No file writes
# ❌ No approvals
# ❌ No LangGraph
# ❌ No control flow

print("\n=== DONE (Phase 4 proposals only) ===\n")
