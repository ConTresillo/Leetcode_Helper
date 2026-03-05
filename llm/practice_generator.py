from llm.llm_client import LLMClient


SYSTEM_PROMPT = """
You suggest practice problems.
Return a clean bullet list of problem identifiers only.
No explanations.
"""


class PracticeGenerator:
    def __init__(self, llm: LLMClient):
        self.llm = llm

    def generate(self, *, topic: str) -> list[str]:
        raw = self.llm.complete(
            system=SYSTEM_PROMPT,
            user=f"Suggest practice problems for topic: {topic}",
        )

        return [
            line.strip("- ").strip()
            for line in raw.splitlines()
            if line.strip()
        ]
