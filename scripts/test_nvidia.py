
import sys
from pathlib import Path

# Add project root to Python import path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from agent.provider import get_nvidia_client, get_nvidia_model


def main():
    client = get_nvidia_client()
    model = get_nvidia_model()

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "user",
                "content": "Reply with exactly: NVIDIA API connected",
            }
        ],
        temperature=0,
        max_tokens=30,
    )

    print("Model:", model)
    print("Response:", response.choices[0].message.content)


if __name__ == "__main__":
    main()
