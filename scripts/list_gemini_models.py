
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from agent.gemini_provider import get_gemini_client


def main():
    client = get_gemini_client()

    print("Checking models available for your API key...\n")

    try:
        for model in client.models.list():
            name = getattr(model, "name", None)
            actions = getattr(model, "supported_actions", [])

            if name:
                print("Model:", name)
                print("Supported actions:", actions)
                print("-" * 50)

    except Exception as error:
        print("Error while listing models:", error)


if __name__ == "__main__":
    main()
