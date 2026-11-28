
import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


def get_nvidia_client() -> OpenAI:
    """Create an NVIDIA NIM API client."""

    api_key = os.getenv("NVIDIA_API_KEY")
    base_url = os.getenv(
        "NVIDIA_BASE_URL",
        "https://integrate.api.nvidia.com/v1",
    )

    if not api_key:
        raise RuntimeError(
            "NVIDIA_API_KEY is missing. Configure it in your .env file."
        )

    return OpenAI(
        api_key=api_key,
        base_url=base_url,
        timeout=60.0,
        max_retries=2,
    )


def get_nvidia_model() -> str:
    """Return the configured model identifier."""

    model = os.getenv("NVIDIA_MODEL")

    if not model:
        raise RuntimeError(
            "NVIDIA_MODEL is missing. Set it in your .env file."
        )

    return model
