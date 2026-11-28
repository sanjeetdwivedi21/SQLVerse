
from agent.gemini_provider import (
    get_gemini_client,
    get_gemini_model,
)
from agent.prompt import build_system_prompt, build_user_prompt


def generate_sql(question: str, schema_context: str) -> str:
    user_prompt = build_user_prompt(question)
    system_prompt = build_system_prompt(schema_context)

    client = get_gemini_client()
    model = get_gemini_model()

    response = client.models.generate_content(
        model=model,
        contents=(
            system_prompt
            + "\n\nUSER BUSINESS QUESTION:\n"
            + user_prompt
        ),
        config={
            "temperature": 0,
            "max_output_tokens": 2048,
            "thinking_config": {
                "thinking_budget": 0,
            },
        },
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
