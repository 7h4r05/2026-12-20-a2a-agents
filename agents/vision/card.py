from a2a.types import AgentCard, AgentCapabilities, AgentInterface
from core.config import VISION_PORT

from skills import vision_agent_skills, INPUT_MODES

VISION_AGENT_CARD = AgentCard(
    name="Vision Agent",
    description="Analyzes images: checks whether an image matches the prompt it was generated from, and describes what an image shows.",
    version="0.0.1",
    default_input_modes=INPUT_MODES,
    default_output_modes=["text/plain", "application/json"],
    capabilities=AgentCapabilities(streaming=True, extended_agent_card=False),
    supported_interfaces=[
        AgentInterface(
            protocol_binding="JSONRPC",
            url=f"http://127.0.0.1:{VISION_PORT}",
            protocol_version="1.0",
        )
    ],
    skills=vision_agent_skills,
)
