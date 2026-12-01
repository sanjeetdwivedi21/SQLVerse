
import time

from agent.gemini_provider import (
    get_gemini_client,
    get_gemini_model,
)
from agent.prompt import build_system_prompt, build_user_prompt


MAX_RETRIES = 3
RETRY_DELAY = 2


def _is_retryable_error(error: Exception) -> bool:
    """Identify temporary Gemini/API errors that may recover."""

    status_code = getattr(error, "code", None)

    if status_code is None:
        status_code = getattr(error, "status_code", None)

    if status_code in (408, 429, 500, 502, 503, 504):
        return True

    error_text = str(error).lower()

    temporary_keywords = (
        "503",
        "unavailable",
        "high demand",
        "429",
        "rate limit",
        "timed out",
        "timeout",
        "connection reset",
        "connection error",
    )

    return any(keyword in error_text for keyword in temporary_keywords)


def _generate_content_with_retry(client, model, contents, config):
    """Retry temporary Gemini errors with exponential backoff."""

    for attempt in range(MAX_RETRIES):
        try:
            return client.models.generate_content(
                model=model,
                contents=contents,
                config=config,
            )

        except Exception as error:
            if (
                attempt == MAX_RETRIES - 1
                or not _is_retryable_error(error)
            ):
                raise

            delay = RETRY_DELAY * (2 ** attempt)

            print(
                f"Gemini temporarily unavailable. "
                f"Retry {attempt + 1}/{MAX_RETRIES - 1} "
                f"in {delay}s..."
            )

            time.sleep(delay)


def generate_sql(question: str, schema_context: str) -> str:
    user_prompt = build_user_prompt(question)
    system_prompt = build_system_prompt(schema_context)

    client = get_gemini_client()
    model = get_gemini_model()

    contents = (
        system_prompt
        + "\n\nUSER BUSINESS QUESTION:\n"
        + user_prompt
    )

    config = {
        "temperature": 0,
        "max_output_tokens": 2048,
        "thinking_config": {
            "thinking_budget": 0,
        },
    }

    response = _generate_content_with_retry(
        client=client,
        model=model,
        contents=contents,
        config=config,
    )

    # Check finish reason when candidate metadata is available.
    candidates = getattr(response, "candidates", None)

    if candidates:
        finish_reason = candidates[0].finish_reason

        if finish_reason and str(finish_reason).endswith("MAX_TOKENS"):
            raise RuntimeError(
                "Gemini SQL response was truncated because it "
                "reached the output token limit."
            )

    sql = getattr(response, "text", None)

    if not sql or not sql.strip():
        raise RuntimeError("Gemini returned an empty SQL response.")

    sql = sql.strip()

    # Remove Markdown code fences if Gemini includes them.
    if sql.startswith("```"):
        lines = sql.splitlines()

        if lines and lines[0].startswith("```"):
            lines = lines[1:]

        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]

        sql = "\n".join(lines).strip()

    if not sql:
        raise RuntimeError("Gemini returned an empty SQL response.")

    return sql
