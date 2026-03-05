from llm.llm_client import LLMClient


SYSTEM_PROMPT = """
You are an educational content generator.
You ONLY produce lecture text.
Do not mention files, saving, or next steps.
"""


class LectureGenerator:
    def __init__(self, llm: LLMClient):
        self.llm = llm

    def generate(self, *, topic: str) -> str:
        return self.llm.complete(
            system=SYSTEM_PROMPT,
            user=f"Write a clear lecture on the topic: {topic}",
        )
