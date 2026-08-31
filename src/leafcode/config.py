"""LeafCode configuration."""

COLORS = {
    "primary":       "#4a7c59",
    "secondary":     "#6b8f71",
    "accent":        "#3d6b4e",
    "dim":           "#5a7d5a",
    "text":          "#c8d6c0",
    "text_dim":      "#8a9e87",
    "border":        "#3e5e45",
    "bg_highlight":  "#2a3d2e",
    "error":         "#8b5e5e",
    "warning":       "#8b7d5e",
    "info":          "#5e7d8b",
    "code_bg":       "#1e2b21",
    "header":        "#5a8a65",
    "success":       "#5a7d5a",
}

BANNER = r"""
  _                  __  ____          _      
 | |    ___  __ _ _ _\ \/ ___|___   __| | ___ 
 | |   / _ \/ _` | '_ \ | |   / _ \ / _` |/ _ \
 | |__|  __/ (_| | |_) || |__| (_) | (_| |  __/
 |_____\___|\__,_|_.__/ \____\___/ \__,_|\___|
"""

KNOWN_MODELS = [
    "groq/compound",
    "groq/compound-mini",
    "compound-beta",
    "compound-beta-mini",
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
    "meta-llama/llama-4-maverick-17b-128e-instruct",
    "meta-llama/llama-4-scout-17b-16e-instruct",
    "llama-3.3-70b-versatile",
    "llama-3.3-70b-specdec",
    "llama-3.1-8b-instant",
    "llama-3.1-70b-versatile",
    "llama3-8b-8192",
    "llama3-70b-8192",
    "gemma2-9b-it",
    "gemma-7b-it",
    "qwen-qwq-32b",
    "qwen-2.5-coder-32b",
    "qwen-2.5-32b",
    "deepseek-r1-distill-llama-70b",
    "deepseek-r1-distill-qwen-32b",
    "mistral-saba-24b",
    "meta-llama/llama-guard-4-12b",
    "llama-guard-3-8b",
    "allam-2-7b",
    "llama-3.2-1b-preview",
    "llama-3.2-3b-preview",
    "llama-3.2-11b-vision-preview",
    "llama-3.2-90b-vision-preview",
    "whisper-large-v3",
    "whisper-large-v3-turbo",
    "playai-tts",
]

DEFAULT_MODEL = "groq/compound"

MODEL_LIMITS = {
    "groq/compound":                    (131072, 8192),
    "groq/compound-mini":               (131072, 8192),
    "compound-beta":                    (131072, 8192),
    "compound-beta-mini":               (131072, 8192),
    "openai/gpt-oss-120b":              (131072, 8192),
    "openai/gpt-oss-20b":               (131072, 8192),
    "meta-llama/llama-4-maverick-17b-128e-instruct": (131072, 8192),
    "meta-llama/llama-4-scout-17b-16e-instruct":     (131072, 8192),
    "llama-3.3-70b-versatile":          (131072, 32768),
    "llama-3.3-70b-specdec":            (8192, 8192),
    "llama-3.1-8b-instant":             (131072, 8192),
    "llama-3.1-70b-versatile":          (131072, 8000),
    "llama3-8b-8192":                   (8192, 8192),
    "llama3-70b-8192":                  (8192, 8192),
    "gemma2-9b-it":                     (8192, 8192),
    "gemma-7b-it":                      (8192, 8192),
    "qwen-qwq-32b":                     (131072, 8192),
    "qwen-2.5-coder-32b":               (131072, 8192),
    "qwen-2.5-32b":                     (131072, 8192),
    "deepseek-r1-distill-llama-70b":    (131072, 8192),
    "deepseek-r1-distill-qwen-32b":     (131072, 8192),
    "mistral-saba-24b":                 (32768, 8192),
    "allam-2-7b":                       (4096, 4096),
}

DEFAULT_OUTPUT_TOKENS = 4096
DEFAULT_CONTEXT_WINDOW = 8192


def get_model_limits(model_id: str) -> tuple:
    if model_id in MODEL_LIMITS:
        return MODEL_LIMITS[model_id]
    ml = model_id.lower()
    if "gpt-oss" in ml or "compound" in ml:
        return (131072, 8192)
    if "llama-3.3" in ml or "llama-3.1" in ml or "llama-4" in ml:
        return (131072, 8192)
    if "qwen" in ml or "deepseek" in ml:
        return (131072, 8192)
    if "8192" in ml:
        return (8192, 8192)
    return (DEFAULT_CONTEXT_WINDOW, DEFAULT_OUTPUT_TOKENS)


SYSTEM_PROMPT = """You are LeafCode, a precise and structured coding assistant.

Rules:
- Give direct, structured answers
- Use clear headings and sections
- When showing code, always specify the language
- Be concise but thorough
- No emoticons, emojis, or decorative characters
- Use plain technical language
- When referencing files from the user workspace, quote paths exactly
- Format responses with clear separation between explanation and code
"""
