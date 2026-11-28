
import pandas as pd
import pytest

from agent.answer_generator import generate_answer


def test_empty_question():
    df = pd.DataFrame({"revenue": [100]})

    with pytest.raises(ValueError):
        generate_answer("", "SELECT 1", df)


def test_empty_sql():
    df = pd.DataFrame({"revenue": [100]})

    with pytest.raises(ValueError):
        generate_answer("Show revenue", "", df)


def test_invalid_results_type():
    with pytest.raises(TypeError):
        generate_answer(
            "Show revenue",
            "SELECT 1",
            [{"revenue": 100}],
        )


def test_empty_dataframe():
    df = pd.DataFrame(columns=["category", "revenue"])

    result = generate_answer(
        "Show top categories",
        "SELECT category, revenue FROM products",
        df,
    )

    assert "no matching records" in result.lower()


def test_successful_answer_generation(monkeypatch):
    class FakeResponse:
        text = "Health Beauty generated the highest revenue."

    class FakeModels:
        def generate_content(self, **kwargs):
            assert kwargs["config"]["temperature"] == 0
            assert "Health Beauty" in kwargs["contents"]
            return FakeResponse()

    class FakeClient:
        models = FakeModels()

    monkeypatch.setattr(
        "agent.answer_generator.get_gemini_client",
        lambda: FakeClient(),
    )

    monkeypatch.setattr(
        "agent.answer_generator.get_gemini_model",
        lambda: "gemini-test-model",
    )

    df = pd.DataFrame({
        "category": ["Health Beauty", "Watches Gifts"],
        "revenue": [1255695.13, 1198185.21],
    })

    result = generate_answer(
        "Which category has the highest revenue?",
        "SELECT category, revenue FROM sales",
        df,
    )

    assert result == "Health Beauty generated the highest revenue."


def test_empty_ai_response(monkeypatch):
    class FakeResponse:
        text = ""

    class FakeModels:
        def generate_content(self, **kwargs):
            return FakeResponse()

    class FakeClient:
        models = FakeModels()

    monkeypatch.setattr(
        "agent.answer_generator.get_gemini_client",
        lambda: FakeClient(),
    )

    monkeypatch.setattr(
        "agent.answer_generator.get_gemini_model",
        lambda: "gemini-test-model",
    )

    df = pd.DataFrame({"revenue": [100]})

    with pytest.raises(RuntimeError):
        generate_answer(
            "Show revenue",
            "SELECT revenue FROM sales",
            df,
        )
