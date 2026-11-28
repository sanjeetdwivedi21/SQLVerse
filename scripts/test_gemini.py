
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from agent.gemini_provider import (
    get_gemini_client,
    get_gemini_model,
)




def main():
    client = get_gemini_client()
    model = get_gemini_model()

    print("Configured model:", model)
    print("Testing Gemini API...\n")

    response = client.models.generate_content(
        model=model,
        contents="Reply exactly with the words: GEMINI API CONNECTED",
        config={
            "temperature": 0,
            "max_output_tokens": 512,
            "thinking_config": {
                "thinking_budget": 0
            },
        },
    )

    print("Response object:")
    print(response)

    print("\nResponse text:")
    print(repr(response.text))

    print("\nPrompt feedback:")
    print(response.prompt_feedback)

    print("\nCandidates:")
    print(response.candidates)


if __name__ == "__main__":
    main()
