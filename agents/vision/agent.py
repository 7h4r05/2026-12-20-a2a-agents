import json

from core.config import OLLAMA_URL, OLLAMA_MODEL
from core.ollama_client import OllamaClient
from prompts import (
    build_feedback,
    check_message,
    DESCRIBE_SYSTEM_PROMPT,
    EXTRACT_SYSTEM_PROMPT,
    EXTRACT_SCHEMA,
    CHECK_SCHEMA,
    CHECK_SYSTEM_PROMPT,
)


class VisionAgent:
    def describe(self, image: bytes) -> str:
        client = self.__get_client()
        message = {"role": "user", "content": "Describe in detail what's in the image."}
        response = client.chat(
            messages=[{"role": "system", "content": DESCRIBE_SYSTEM_PROMPT}, message],
            images=[image],
        )
        return response

    def extract_requirements(self, prompt: str) -> list[str]:
        client = self.__get_client()
        message = {"role": "user", "content": f"Prompt: {prompt}"}
        raw = client.chat(
            messages=[{"role": "system", "content": EXTRACT_SYSTEM_PROMPT}, message],
            schema=EXTRACT_SCHEMA,
            think=False,
            max_tokens=2048,
        )
        try:
            elements = json.loads(raw)["elements"]
        except (json.JSONDecodeError, KeyError, TypeError) as exc:
            raise RuntimeError(
                f"extract: model returned invalid JSON: {raw[:200]}"
            ) from exc

        elements = [
            e.strip().lower() for e in elements if isinstance(e, str) and e.strip()
        ]
        elements = list(dict.fromkeys(elements))[:8]
        if not elements:
            raise ValueError(f"No Visual elements found in prompt: {prompt}")
        return elements

    def check(self, image: bytes, description: str, requirements: list[str]) -> dict:
        client = self.__get_client()
        message = {"role": "user", "content": check_message(description, requirements)}
        raw = client.chat(
            messages=[{"role": "system", "content": CHECK_SYSTEM_PROMPT}, message],
            schema=CHECK_SCHEMA,
            images=[image],
            think=False,
            max_tokens=2048,
        )
        try:
            elements = json.loads(raw)["checks"]
        except (json.JSONDecodeError, KeyError, TypeError) as exc:
            raise RuntimeError(
                f"check: model returned invalid JSON: {raw[:200]}"
            ) from exc

        answers = {
            str(c.get("element", "")).strip().lower(): c
            for c in elements
            if isinstance(c, dict)
        }
        result = []
        for r in requirements:
            c = answers.get(r, {})
            result.append(
                {
                    "element": r,
                    "present": c.get("present") is True,
                    "evidence": c.get("evidence", "not checked by the model"),
                }
            )

        missing = [c["element"] for c in result if not c["present"]]
        return {
            "passed": not missing,
            "missing": missing,
            "feedback": build_feedback(missing, description),
            "description": description,
            "checks": result,
        }

    def validate(self, image: bytes, prompt: str) -> dict:
        requirements = self.extract_requirements(prompt)
        description = self.describe(image)
        return self.check(image, description, requirements)

    def __get_client(self):
        return OllamaClient(OLLAMA_MODEL, base_url=OLLAMA_URL)
