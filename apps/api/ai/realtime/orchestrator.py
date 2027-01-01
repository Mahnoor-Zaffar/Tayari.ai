"""AI orchestration service.

Manages the turn-based interview loop:
  1. Load prompt → 2. Generate AI question → 3. Stream to client
  4. Wait for user answer → 5. Append to memory → 6. Repeat
  7. On completion → wrap-up → trigger evaluation
"""

from __future__ import annotations

import logging

from ai.provider import AIProvider, AIResponse
from ai.realtime.memory_manager import ConversationMemory
from ai.realtime.prompt_builder import PromptBuilder
from ai.realtime.transcript_manager import TranscriptManager
from ai.usage.recorder import estimate_cost_cents
from core.config import settings

logger = logging.getLogger(__name__)

WRAP_UP_MESSAGE = (
    "That's all the time we have. Thank you for your responses today. "
    "The interviewer will now step out while the evaluation is prepared."
)

DEFAULT_INITIAL_QUESTION = (
    "Welcome! Let's start with an easy one. Can you describe your approach to designing a scalable web application?"
)


class AIOrchestrator:
    """Manages the AI-driven turn loop for a single interview session."""

    def __init__(
        self,
        provider: AIProvider,
        prompt_builder: PromptBuilder,
        memory: ConversationMemory,
        transcript: TranscriptManager,
        max_tokens: int = 500,
        interview_type: str = "coding",
        duration_minutes: int = 30,
    ) -> None:
        self._provider = provider
        self._prompt_builder = prompt_builder
        self._memory = memory
        self._transcript = transcript
        self._max_tokens = max_tokens
        self._interview_type = interview_type
        self._duration_minutes = duration_minutes
        self._current_question_id = 0
        self._last_question = ""
        self._question_count = 0
        self._tokens_used = 0
        self._cost_cents_used = 0.0
        self._budget_exhausted = False

    async def generate_initial_question(self) -> str:
        """Return the opening question from the AI interviewer (with fallback)."""
        self._current_question_id += 1
        self._question_count += 1
        question = await self._generate_question(is_initial=True)
        if not question:
            logger.warning("AI provider returned no initial question — using fallback")
            question = DEFAULT_INITIAL_QUESTION
        self._last_question = question
        self._memory.append("assistant", question)
        self._transcript.append_static("ai", question)
        return question

    def _max_questions(self) -> int:
        """Return the max question count for this interview type."""
        if self._interview_type == "behavioral":
            return max(12, self._duration_minutes // 2)
        return max(6, self._duration_minutes // 5)

    async def process_answer(self, answer: str) -> str | None:
        """Process a user answer and generate the next AI response.

        Returns the next question text, or None if the interview
        should proceed to wrap-up (question limit reached).
        """
        self._memory.append("user", answer)
        self._transcript.append_static("user", answer)

        if self._budget_exhausted or self._question_count >= self._max_questions():
            return None

        self._current_question_id += 1
        self._question_count += 1
        next_question = await self._generate_question(is_initial=False)

        if next_question is None:
            return None

        self._last_question = next_question
        self._memory.append("assistant", next_question)
        self._transcript.append_static("ai", next_question)
        return next_question

    async def generate_wrap_up(self) -> str:
        """Generate the concluding remarks from the AI."""
        self._memory.append("assistant", WRAP_UP_MESSAGE)
        self._transcript.append_static("ai", WRAP_UP_MESSAGE)
        return WRAP_UP_MESSAGE

    async def generate_hint(self, question_id: int | None = None) -> str | None:
        """Generate a hint for the current or specified question."""
        if self._budget_exhausted:
            return None
        messages = self._memory.get_all_messages()
        messages.append(
            {
                "role": "user",
                "content": "Can you give me a hint? I'm stuck.",
            }
        )
        response = await self._provider.chat(
            messages=messages,
            system_prompt="You are a helpful interview coach. Give a brief hint (1-2 sentences) "
            "that guides the candidate without giving away the full solution.",
            max_tokens=150,
        )
        self._account_usage(response)
        hint = response.content.strip()
        if hint:
            self._transcript.append_static("ai", hint)
        return hint or None

    async def evaluate(
        self,
        interview_type: str,
        company: str,
        role: str,
        experience_level: str,
        language: str | None = None,
    ) -> dict:
        """Run evaluation on the completed transcript (blocking, in worker)."""
        evaluator_prompt = self._prompt_builder.build_evaluator_prompt(
            interview_type=interview_type,
            company=company,
            role=role,
            experience_level=experience_level,
            language=language,
        )
        transcript_text = self._transcript.full_text
        messages = [
            {"role": "user", "content": f"Here is the interview transcript:\n\n{transcript_text}"},
        ]
        result = await self._provider.structured_output(
            messages=messages,
            response_model=dict,
            system_prompt=evaluator_prompt,
        )
        return result

    async def _generate_question(self, is_initial: bool = False) -> str | None:
        """Call the AI provider to generate the next question.

        Returns the question text, or None if the provider fails or the
        per-interview token/cost budget is spent.
        """
        if self._budget_exhausted:
            return None
        messages = self._memory.get_all_messages()
        try:
            response = await self._provider.chat(
                messages=messages,
                max_tokens=self._max_tokens,
            )
            self._account_usage(response)
            return response.content.strip()
        except Exception as exc:
            logger.error("AI generation failed: %s", exc)
            return None

    def _account_usage(self, response: AIResponse) -> None:
        """Add a response's tokens and estimated cost to this interview's spend."""
        usage = response.usage or {}
        prompt_tokens = usage.get("prompt_tokens") or 0
        completion_tokens = usage.get("completion_tokens") or 0
        total_tokens = usage.get("total_tokens") or (prompt_tokens + completion_tokens)

        self._tokens_used += total_tokens
        self._cost_cents_used += estimate_cost_cents(response.model, prompt_tokens, completion_tokens)

        if (
            self._tokens_used >= settings.AI_MAX_TOKENS_PER_INTERVIEW
            or self._cost_cents_used >= settings.AI_COST_CAP_DOLLARS * 100
        ):
            self._budget_exhausted = True
            logger.warning(
                "Interview AI budget exhausted: %d tokens, %.2f cents; switching to wrap-up",
                self._tokens_used,
                self._cost_cents_used,
            )

    @property
    def last_question(self) -> str:
        return self._last_question
