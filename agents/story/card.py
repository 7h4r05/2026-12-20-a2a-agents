from a2a.types import AgentCard, AgentCapabilities, AgentInterface
from core.config import STORY_PORT

from skills import story_agent_skills, INPUT_MODES

STORY_AGENT_CARD = AgentCard(
    name="Story Agent",
    description="Writes short English stories from a prompt and an optional image. "
    "Stories about an image are also read aloud.",
    version="0.0.1",
    default_input_modes=INPUT_MODES,
    default_output_modes=["text/plain", "audio/wav"],
    capabilities=AgentCapabilities(streaming=True, extended_agent_card=False),
    supported_interfaces=[
        AgentInterface(
            protocol_binding="JSONRPC",
            url=f"http://127.0.0.1:{STORY_PORT}",
            protocol_version="1.0",
        )
    ],
    skills=story_agent_skills,
)
