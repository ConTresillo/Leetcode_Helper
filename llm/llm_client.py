import time
from groq import Groq


class LLMClient:
    """
    Thin wrapper over Groq with enforced rate limiting.

    Guarantees:
    - LLM never touches state
    - LLM never touches filesystem
    - All calls are throttled
    """

    def __init__(
        self,
        *,
        api_key: str,
        model: str,
        temperature: float = 0.3,
        min_interval_sec: float = 1.0,  # 👈 rate limit
    ):
        self.client = Groq(api_key=api_key)
        self.model = model
        self.temperature = temperature
        self.min_interval_sec = min_interval_sec

        self._last_call_ts: float | None = None

    def _throttle(self) -> None:
        if self._last_call_ts is None:
            return

        elapsed = time.time() - self._last_call_ts
        remaining = self.min_interval_sec - elapsed

        if remaining > 0:
            time.sleep(remaining)

    def complete(self, *, system: str, user: str) -> str:
        # enforce rate limit
        self._throttle()

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=self.temperature,
        )

        # mark call time AFTER success
        self._last_call_ts = time.time()

        return response.choices[0].message.content.strip()
