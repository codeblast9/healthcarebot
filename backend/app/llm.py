import logging
from typing import Any, List, Optional

import google.genai as genai
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import BaseMessage, AIMessage
from langchain_core.outputs import ChatResult, ChatGeneration
from app.config import settings

logger = logging.getLogger(__name__)
_llm = None


class GoogleGenAIChatModel(BaseChatModel):
    """
    LangChain-compatible wrapper around google.genai.Client.

    Why a custom wrapper:
      - google.genai (new SDK) is not natively supported by LangChain
      - langchain_google_genai uses the older google-generativeai SDK
      - This adapter bridges the two: takes LangChain messages,
        converts to a single prompt string, calls Gemini, returns AIMessage
    """

    def __init__(self, *, model: str, api_key: str, temperature: float = 0.1):
        super().__init__()
        object.__setattr__(self, "_model", model)
        object.__setattr__(self, "_temperature", temperature)
        object.__setattr__(self, "_client", genai.Client(api_key=api_key))

    @property
    def _llm_type(self) -> str:
        # Only defined ONCE — duplicate caused Python to silently discard the first
        return "google-genai-chat"

    def _messages_to_prompt(self, messages: List[BaseMessage]) -> str:
        """Concatenates all messages into a single prompt string for Gemini."""
        parts: List[str] = []
        for m in messages:
            role = (
                getattr(m, "type", None)
                or getattr(m, "role", None)
                or m.__class__.__name__
            )
            parts.append(f"{role}: {m.content}")
        return "\n".join(parts)

    def _generate(
        self,
        messages: List[BaseMessage],
        stop: Optional[List[str]] = None,
        **kwargs: Any,
    ) -> ChatResult:
        prompt = self._messages_to_prompt(messages)
        resp = self._client.models.generate_content(
            model=self._model,
            contents=prompt,
        )
        text = getattr(resp, "text", "") or ""
        return ChatResult(generations=[ChatGeneration(message=AIMessage(content=text))])


def get_llm() -> GoogleGenAIChatModel:
    """Returns singleton Gemini 1.5 Flash instance."""
    global _llm
    if _llm is None:
        logger.info("Initializing Gemini 1.5 Flash")
        _llm = GoogleGenAIChatModel(
            model="gemini-2.5-flash",
            api_key=settings.GEMINI_API_KEY,
            temperature=0.1,
        )
        logger.info("✓ LLM ready")
    return _llm