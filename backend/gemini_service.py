"""
Gemini AI Service — Smart Resume AI
Google Gemini integration using the latest google-genai SDK (v2+).
Reads GEMINI_API_KEY from environment / .env file.
"""

import os
from dotenv import load_dotenv
load_dotenv()

# ─── SDK import ───────────────────────────────────────────────────────────────
try:
    from google import genai
    from google.genai import types as genai_types
    GENAI_AVAILABLE = True
except ImportError:
    GENAI_AVAILABLE = False

# ─── Model names (latest as of 2025) ─────────────────────────────────────────
GEMINI_MODEL      = "gemini-2.5-flash"            # fast, low-latency



class GeminiService:
    """
    Wrapper around the google-genai v2 SDK.
    All public methods return plain strings — never raise to callers.
    """

    def __init__(self):
        self._client = None
        self._error: str | None = None
        self._initialize()

    def _initialize(self):
        if not GENAI_AVAILABLE:
            self._error = (
                "⚠️ google-genai package is not installed. "
                "Run: pip install google-genai"
            )
            return

        api_key = os.environ.get("GEMINI_API_KEY", "").strip()
        if not api_key:
            self._error = (
                "⚠️ GEMINI_API_KEY is not set. "
                "Add GEMINI_API_KEY=your_key to your .env file and restart the app."
            )
            return

        try:
            self._client = genai.Client(api_key=api_key)
            self._error = None
        except Exception as exc:
            self._error = f"⚠️ Gemini initialization failed: {exc}"

    @property
    def is_ready(self) -> bool:
        return self._client is not None and self._error is None

    @property
    def error_message(self) -> str | None:
        return self._error

    def generate_with_system(
        self,
        system_prompt: str,
        user_message: str,
        conversation_history: list | None = None,
        max_tokens: int = 1500,
        use_pro: bool = False,
    ) -> str:
        """
        Call Gemini with a system instruction and optional conversation history.
        Returns response text or an error string starting with '⚠️'.
        """
        if not self.is_ready:
            return self._error or "⚠️ Gemini service is not available."

        model_name = GEMINI_MODEL

        try:
            # Build contents list (google-genai v2 format)
            contents = []

            if conversation_history:
                for msg in conversation_history[-10:]:
                    role = msg.get("role", "user")
                    # SDK uses "model" for assistant turns
                    sdk_role = "model" if role == "assistant" else "user"
                    contents.append(
                        genai_types.Content(
                            role=sdk_role,
                            parts=[genai_types.Part(text=msg["content"])],
                        )
                    )

            contents.append(
                genai_types.Content(
                    role="user",
                    parts=[genai_types.Part(text=user_message)],
                )
            )

            config = genai_types.GenerateContentConfig(
                system_instruction=system_prompt,
                max_output_tokens=max_tokens,
                temperature=0.7,
            )

            response = self._client.models.generate_content(
                model=model_name,
                contents=contents,
                config=config,
            )

            # Extract text safely
            if response and response.text:
                return response.text.strip()

            return "⚠️ Gemini returned an empty response. Please try again."

        except Exception as exc:
            return _classify_error(exc)


# ─── Error classifier ─────────────────────────────────────────────────────────

def _classify_error(exc: Exception) -> str:
    msg = str(exc).lower()

    if "api_key" in msg or "api key" in msg or ("invalid" in msg and "key" in msg):
        return (
            "⚠️ Invalid Gemini API key. "
            "Check that GEMINI_API_KEY in your .env file is correct.\n"
            "Get a key at: https://aistudio.google.com/app/apikey"
        )
    if "quota" in msg or "rate" in msg or "429" in msg or "resource_exhausted" in msg:
        return (
            "⚠️ Gemini rate limit reached. You've hit your API quota. "
            "Wait a moment and try again."
        )
    if "timeout" in msg:
        return "⚠️ Request timed out. Please try again."
    if "network" in msg or "connection" in msg or "unavailable" in msg:
        return "⚠️ Network error reaching Gemini API. Check your internet connection."
    if "permission" in msg or "403" in msg:
        return (
            "⚠️ Permission denied. Your API key may not have access to this Gemini model. "
            "Verify at https://aistudio.google.com/app/apikey"
        )

    return f"⚠️ Gemini error: {exc}"


# ─── Module-level singleton ───────────────────────────────────────────────────

_service: GeminiService | None = None


def get_gemini_service() -> GeminiService:
    """Return (and cache) the shared GeminiService instance."""
    global _service
    if _service is None:
        _service = GeminiService()
    return _service


def call_gemini(
    system_prompt: str,
    user_message: str,
    conversation_history: list | None = None,
    max_tokens: int = 1500,
    use_pro: bool = False,
) -> str:
    """
    Convenience function for calling Gemini.
    Always safe to call — returns an error string if something goes wrong.
    """
    svc = get_gemini_service()
    return svc.generate_with_system(
        system_prompt=system_prompt,
        user_message=user_message,
        conversation_history=conversation_history,
        max_tokens=max_tokens,
        use_pro=use_pro,
    )
