from a2a.types import AgentCard, AgentCapabilities, AgentInterface
from core.config import STORY_TEXT_PORT

from skills import story_text_agent_skills, INPUT_MODES

STORY_TEXT_AGENT_CARD = AgentCard(
    name="StoryText Agent",
    description="Writes short English stories, suitable for reading aloud, from a topic or a scene description.",
    version="0.0.1",
    default_input_modes=INPUT_MODES,
    default_output_modes=["text/plain"],
    capabilities=AgentCapabilities(streaming=True, extended_agent_card=False),
    supported_interfaces=[
        AgentInterface(
            protocol_binding="JSONRPC",
            url=f"http://127.0.0.1:{STORY_TEXT_PORT}",
            protocol_version="1.0",
        )
    ],
    skills=story_text_agent_skills,
)
