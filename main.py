from core.config import OLLAMA_MODEL, OLLAMA_URL
from core.ollama_client import OllamaClient
from core.a2a_client import A2AClient, AgentResponse
from pathlib import Path
from uuid import uuid4
import asyncio
import json


EXTENSIONS = { "image/png":"png", "image/jpeg":"jpg", "audio/wav":"wav"}

async def plan(prompt: str, skills: dict[str, str]) -> list[str]:
    plan_schema =  {
        "type": "object",
        "properties": {"steps": {"type": "array", "items": {"enum": list(skills)}}},
        "required": ["steps"],
    }
    skill_list = "\n".join(f"- {id}: {desc}" for id, desc in skills.items())
    system = (
        "Choose the skills needed to fulfil the user's request, in execution order. "
        "Use only these skills:\n" + skill_list
    )

    client = OllamaClient(OLLAMA_MODEL, base_url=OLLAMA_URL)
    messages = [
        { "role": "system", "content": system },
        { "role": "user", "content": prompt }
    ]
    raw = client.chat(messages=messages, schema=plan_schema)
    return json.loads(raw)["steps"]

def save(out_dir: Path, response: AgentResponse):
    out_dir.mkdir(parents=True, exist_ok=True)

    for file in response.files:
        name = "image" if file.media_type.startswith("image/") else "story"
        (out_dir / f"{name}.{EXTENSIONS[file.media_type]}").write_bytes(file.data)

    if response.text:
        (out_dir / "story.txt").write_text("\n".join(response.text))

async def on_status(text: str) -> None:
    print(f" {text}")

async def main():
    print("Write a prompt to execute")
    prompt = input()
    client = A2AClient()
    cards = await client.discovery()
    main_skills = { s.id: s.description for card in cards for s in card.skills if s.id in ("text-to-image", "create-story")}

    out_dir = Path("output") /uuid4().hex
    image = None
    steps = await plan(prompt, main_skills)
    print(f"Planned steps: \n{"\n".join(steps)}")

    for skill in steps:
        try:
            response = await client.call_agent(prompt, skill, image, on_status=on_status)
        except (RuntimeError, LookupError) as exc:
            print(f"Step {skill} failed: {exc}")
            return
        images = [f for f in response.files if f.media_type.startswith("image/")]
        if images:
            image = images[0]
        save(out_dir=out_dir, response=response)



if __name__ == "__main__":
    asyncio.run(main())
