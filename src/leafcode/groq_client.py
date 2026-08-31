"""Groq Cloud API client with metrics tracking."""

import os
import time
from typing import Optional
from dataclasses import dataclass
from groq import Groq

from .config import DEFAULT_MODEL, SYSTEM_PROMPT, KNOWN_MODELS, get_model_limits


@dataclass
class ResponseMetrics:
    latency_ms: float = 0.0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    tokens_per_second: float = 0.0
    model: str = ""
    rate_limit_requests: Optional[str] = None
    rate_limit_tokens: Optional[str] = None
    rate_remaining_requests: Optional[str] = None
    rate_remaining_tokens: Optional[str] = None
    rate_reset_requests: Optional[str] = None
    rate_reset_tokens: Optional[str] = None


class GroqClient:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GROQ_API_KEY", "")
        if not self.api_key:
            raise ValueError("GROQ_API_KEY not set.")
        self.client = Groq(api_key=self.api_key)
        self.model = DEFAULT_MODEL
        self.history: list = []
        self.system_prompt = SYSTEM_PROMPT
        self.last_metrics: Optional[ResponseMetrics] = None

    def set_model(self, model_id: str):
        self.model = model_id

    def clear_history(self):
        self.history = []

    def list_models(self) -> list:
        try:
            response = self.client.models.list()
            api_models = []
            api_ids = set()
            for m in response.data:
                api_models.append({
                    "id": m.id,
                    "owned_by": getattr(m, "owned_by", "-"),
                    "created": getattr(m, "created", None),
                })
                api_ids.add(m.id)
            for known_id in KNOWN_MODELS:
                if known_id not in api_ids:
                    api_models.append({"id": known_id, "owned_by": "catalog", "created": None})
            api_models.sort(key=lambda x: (x["id"] != self.model, x["id"]))
            return api_models
        except Exception:
            return [{"id": m, "owned_by": "catalog", "created": None} for m in KNOWN_MODELS]

    def chat(self, user_message: str, file_context: Optional[str] = None) -> str:
        content = ""
        if file_context:
            content += f"The user has included the following file for reference:\n\n{file_context}\n\n"
        content += user_message
        self.history.append({"role": "user", "content": content})
        messages = [{"role": "system", "content": self.system_prompt}]
        messages.extend(self.history)
        _, max_output = get_model_limits(self.model)
        start = time.perf_counter()
        try:
            response = self.client.chat.completions.with_raw_response.create(
                model=self.model,
                messages=messages,
                max_tokens=max_output,
                temperature=0.4,
                top_p=0.9,
                stream=False,
            )
            elapsed_ms = (time.perf_counter() - start) * 1000.0
            headers = response.headers if hasattr(response, "headers") else {}
            parsed = response.parse()
            assistant_message = parsed.choices[0].message.content
            usage = parsed.usage
            pt = getattr(usage, "prompt_tokens", 0) if usage else 0
            ct = getattr(usage, "completion_tokens", 0) if usage else 0
            tt = getattr(usage, "total_tokens", 0) if usage else 0
            tps = ct / (elapsed_ms / 1000.0) if elapsed_ms > 0 and ct > 0 else 0.0
            self.last_metrics = ResponseMetrics(
                latency_ms=elapsed_ms,
                prompt_tokens=pt,
                completion_tokens=ct,
                total_tokens=tt,
                tokens_per_second=tps,
                model=self.model,
                rate_limit_requests=headers.get("x-ratelimit-limit-requests"),
                rate_limit_tokens=headers.get("x-ratelimit-limit-tokens"),
                rate_remaining_requests=headers.get("x-ratelimit-remaining-requests"),
                rate_remaining_tokens=headers.get("x-ratelimit-remaining-tokens"),
                rate_reset_requests=headers.get("x-ratelimit-reset-requests"),
                rate_reset_tokens=headers.get("x-ratelimit-reset-tokens"),
            )
            self.history.append({"role": "assistant", "content": assistant_message})
            if len(self.history) > 40:
                self.history = self.history[-40:]
            return assistant_message
        except Exception as e:
            self.history.pop()
            raise RuntimeError(f"Groq API error: {str(e)}")
