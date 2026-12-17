from a2a.types import AgentCard, AgentCapabilities, AgentInterface
from core.config import IMAGE_PORT

from skills import image_agent_skills, INPUT_MODES

IMAGE_AGENT_CARD = AgentCard(
    name="Image Agent",
    description="Generates images from text prompts and checks each one against the prompt before returning it.",
    version="0.0.1",
    default_input_modes=INPUT_MODES,
    default_output_modes=["image/png", "application/json"],
    capabilities=AgentCapabilities(streaming=True, extended_agent_card=False),
    supported_interfaces=[
        AgentInterface(
            protocol_binding="JSONRPC",
            url=f"http://127.0.0.1:{IMAGE_PORT}",
            protocol_version="1.0",
        )
    ],
    skills=image_agent_skills,
)
