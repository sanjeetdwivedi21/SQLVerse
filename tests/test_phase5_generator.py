
import pytest

from agent.prompt import build_system_prompt, build_user_prompt
from agent.sql_generator import generate_sql


def test_user_prompt():
    assert build_user_prompt(" Total sales ") == "Total sales"


def test_empty_question():
    with pytest.raises(ValueError):
        build_user_prompt("")


def test_question_too_long():
    with pytest.raises(ValueError):
        build_user_prompt("x" * 2001)


def test_empty_schema():
    with pytest.raises(ValueError):
        build_system_prompt("")


def test_schema_in_prompt():
    prompt = build_system_prompt("orders: order_id, customer_id")

    assert "orders: order_id, customer_id" in prompt
    assert "SQLite" in prompt


def test_sql_fence_cleanup(monkeypatch):
    class FakeResponse:
        text = "```sql\nSELECT 1 LIMIT 500;\n```"

    class FakeModels:
        def generate_content(self, **kwargs):
            return FakeResponse()

    class FakeClient:
        models = FakeModels()

    monkeypatch.setattr(
        "agent.sql_generator.get_gemini_client",
        lambda: FakeClient(),
    )

    monkeypatch.setattr(
        "agent.sql_generator.get_gemini_model",
        lambda: "gemini-test-model",
    )

    result = generate_sql(
        "Show me sales",
        "orders and order_items",
    )

    assert result == "SELECT 1 LIMIT 500;"


def test_empty_ai_response(monkeypatch):
    class FakeResponse:
        text = ""

    class FakeModels:
        def generate_content(self, **kwargs):
            return FakeResponse()

    class FakeClient:
        models = FakeModels()

    monkeypatch.setattr(
        "agent.sql_generator.get_gemini_client",
        lambda: FakeClient(),
    )

    monkeypatch.setattr(
        "agent.sql_generator.get_gemini_model",
        lambda: "gemini-test-model",
    )

    with pytest.raises(RuntimeError):
        generate_sql(
            "Show sales",
            "orders",
        )


def test_none_ai_response(monkeypatch):
    class FakeResponse:
        text = None

    class FakeModels:
        def generate_content(self, **kwargs):
            return FakeResponse()

    class FakeClient:
        models = FakeModels()

    monkeypatch.setattr(
        "agent.sql_generator.get_gemini_client",
        lambda: FakeClient(),
    )

    monkeypatch.setattr(
        "agent.sql_generator.get_gemini_model",
        lambda: "gemini-test-model",
    )

    with pytest.raises(RuntimeError):
        generate_sql(
            "Show sales",
            "orders",
        )
