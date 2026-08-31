"""Model utilities."""

from .config import KNOWN_MODELS


def search_models(query: str, models: list) -> list:
    q = query.lower()
    return [m for m in models if q in m["id"].lower()]


def is_chat_model(model_id: str) -> bool:
    skip = ["whisper", "tts", "playai"]
    ml = model_id.lower()
    return not any(k in ml for k in skip)


def get_model_family(model_id: str) -> str:
    ml = model_id.lower()
    families = {
        "llama-4": "Llama 4", "llama-3.3": "Llama 3.3",
        "llama-3.2": "Llama 3.2", "llama-3.1": "Llama 3.1",
        "llama3": "Llama 3", "gemma": "Gemma", "mistral": "Mistral",
        "qwen": "Qwen", "deepseek": "DeepSeek", "compound": "Compound",
        "gpt-oss": "GPT-OSS", "whisper": "Whisper", "playai": "PlayAI",
        "allam": "Allam",
    }
    for key, family in families.items():
        if key in ml:
            return family
    return "Other"
