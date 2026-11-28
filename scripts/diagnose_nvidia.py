
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from agent.provider import get_nvidia_client, get_nvidia_model


def main():
    client = get_nvidia_client()
    model = get_nvidia_model()

    print("Configured model:", model)
    print("\nChecking model catalog...")

    try:
        models = client.models.list()
        model_ids = [item.id for item in models.data]

        print("Models endpoint: SUCCESS")
        print("Models available:", len(model_ids))
        print("Configured model listed:", model in model_ids)

        if model not in model_ids:
            print("\nConfigured model was not found in the returned list.")
            print("Some returned model IDs:")
            for model_id in model_ids[:15]:
                print("-", model_id)

    except Exception as e:
        print("Models endpoint failed:", type(e).__name__)
        print(str(e))

    print("\nChecking chat completion...")

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "user",
                    "content": "Reply exactly: API TEST OK",
                }
            ],
            temperature=0,
            max_tokens=30,
        )

        print("Chat endpoint: SUCCESS")
        print("Response:", response.choices[0].message.content)

    except Exception as e:
        print("Chat endpoint: FAILED")
        print("Error type:", type(e).__name__)
        print("HTTP status:", getattr(e, "status_code", "Unknown"))
        print("Error details:", str(e))


if __name__ == "__main__":
    main()

