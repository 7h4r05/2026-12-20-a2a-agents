import json
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from core.config import OLLAMA_NUM_CTX, REQUEST_TIMEOUT, OLLAMA_URL
from core.file import bytes_to_base64


class OllamaClient:
    def __init__(self, model: str, *, base_url: str | None = None):
        self.base_url = (base_url or OLLAMA_URL).rstrip("/")
        self.model = model

    def chat(
        self,
        messages: list[dict],
        format_json: bool = False,
        images: list[bytes] | None = None,
        schema: dict[str, Any] | None = None,
        think: bool = False,
        max_tokens: int = 4096
    ) -> str:
        if images:
            messages[-1]["images"] = [bytes_to_base64(img) for img in images]
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "think": think,
            # num_predict stops a model that loops instead of waiting for the timeout.
            "options": {"num_ctx": OLLAMA_NUM_CTX, "num_predict": max_tokens},
        }

        if schema:
            payload["format"] = schema
        elif format_json:
            payload["format"] = "json"
        data = self.__chat_request(payload)

        try:
            content = data["message"]["content"].strip()
        except (AttributeError, KeyError) as exc:
            raise RuntimeError("Ollama returned an invalid response.") from exc

        # A thinking model can spend the whole num_predict budget on thinking
        # and return an empty answer.
        if not content and data.get("done_reason") == "length":
            raise RuntimeError(
                f"Ollama hit num_predict={max_tokens} before answering."
            )
        return content

    def __chat_request(self, payload: dict[str, Any]) -> dict[str, Any]:
        request = Request(
            f"{self.base_url}/api/chat",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urlopen(request, timeout=REQUEST_TIMEOUT) as response:
                data = json.loads(response.read().decode("utf-8"))

            if not isinstance(data, dict):
                raise ValueError("Ollama returned an invalid chat response.")

            return data

        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            if exc.code == 404:
                raise RuntimeError(
                    f"Model {self.model} was not found. Run: ollama pull {self.model}"
                ) from exc

            raise RuntimeError(f"Ollama HTTP error ({exc.code}): {detail}") from exc

        except URLError as exc:
            raise RuntimeError(
                f"Could not connect to Ollama at {self.base_url}. "
                "Check that Ollama is running."
            ) from exc

        except TimeoutError as exc:
            raise RuntimeError("Timed out while waiting for Ollama.") from exc

        except json.JSONDecodeError as exc:
            raise RuntimeError("Ollama returned an invalid response.") from exc
