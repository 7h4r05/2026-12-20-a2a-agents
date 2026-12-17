from core.config import OLLAMA_URL, OLLAMA_MODEL
from core.ollama_client import OllamaClient
from prompts import WRITE_STORY_PROMPT, write_story_message


class StoryTextAgent:
    def create_story(self, prompt: str, feedback: str | None = None) -> str:
        client = OllamaClient(OLLAMA_MODEL, base_url=OLLAMA_URL)
        messages = [
            {"role": "system", "content": WRITE_STORY_PROMPT},
            write_story_message(prompt),
        ]
        if feedback:
            messages.append({"role": "user", "content": feedback})
        response = client.chat(messages)

        return response
