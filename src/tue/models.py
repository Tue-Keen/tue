"""Ask a model behind any OpenAI-compatible server, such as LM Studio or Ollama."""

from __future__ import annotations

import json
import os
import re
from http.client import HTTPException
from typing import Any
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

KEY_VARIABLE = "TUE_API_KEY"


class ModelError(RuntimeError):
    """The model gave no usable reply."""


class ChatModel:
    def __init__(self, url: str, model: str, *, timeout: float = 600, reasoning: str | None = None) -> None:
        parts = urlsplit(url)
        if parts.scheme not in ("http", "https") or not parts.hostname:
            raise ValueError("Write the address like http://localhost:1234/v1")
        if "@" in url or parts.query or parts.fragment:
            raise ValueError(f"Do not put a key in the address. Set {KEY_VARIABLE} instead.")
        self.url, self.model, self.timeout, self.reasoning = url.rstrip("/"), model, timeout, reasoning
        self._key = os.environ.get(KEY_VARIABLE, "").strip()

    def __call__(self, system: str, prompt: str) -> str:
        messages = [{"role": "system", "content": system}, {"role": "user", "content": prompt}]
        body: dict[str, Any] = {"model": self.model, "messages": messages, "temperature": 0, "stream": False}
        if self.reasoning:
            body["reasoning_effort"] = self.reasoning
        request = Request(f"{self.url}/chat/completions", json.dumps(body).encode())
        request.add_header("Content-Type", "application/json")
        if self._key:  # "Unredirected": the key goes to this server only
            request.add_unredirected_header("Authorization", f"Bearer {self._key}")
        try:
            with urlopen(request, timeout=self.timeout) as response:
                text = json.loads(response.read())["choices"][0]["message"]["content"] or ""
        except HTTPError as error:
            raise ModelError(f"The server answered with HTTP {error.code}. Is {self.model} loaded?") from None
        except (OSError, HTTPException) as error:
            raise ModelError(f"No answer from the server ({type(error).__name__}). Is it running?") from None
        except (ValueError, KeyError, IndexError, TypeError):
            raise ModelError("The server sent no chat reply. The address usually ends in /v1.") from None
        return re.sub(r"^.*</think>", "", text, flags=re.S).strip()
