from llm.llm_client import LLMClient


SYSTEM_PROMPT = """
You summarize learning progress.
Focus on insights, mistakes, and improvement.
No judgment.
"""


class SummaryGenerator:
    def __init__(self, llm: LLMClient):
        self.llm = llm

    def generate(self, *, drafts: list[str]) -> str:
        joined = "\n\n---\n\n".join(drafts)

        return self.llm.complete(
            system=SYSTEM_PROMPT,
            user=f"Summarize the following drafts:\n{joined}",
        )
