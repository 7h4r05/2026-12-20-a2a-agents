from dataclasses import dataclass
from a2a.types import AgentCard, Role, SendMessageRequest, TaskState, Artifact
from a2a.client import (
    A2ACardResolver,
    ClientConfig,
    create_client,
    AgentCardResolutionError,
)
from a2a.helpers import new_message, new_raw_part, new_text_part, get_message_text
from google.protobuf.json_format import MessageToDict
from collections.abc import Awaitable, Callable
import httpx

from core.config import AGENTS
from core.logger import log


OnStatus = Callable[[str], Awaitable[None]]


@dataclass
class AgentFileTransfer:
    data: bytes
    media_type: str
    filename: str


@dataclass
class AgentResponse:
    files: list[AgentFileTransfer]
    text: list[str]
    data: list[dict]


class A2AClient:
    agent_cards: list[AgentCard]
    agents_by_skill: dict[str, list[AgentCard]]

    def __init__(self, agent_urls: list[str] = AGENTS):
        self.agent_urls = agent_urls
        self.agent_cards = []
        self.agents_by_skill = {}

    async def discovery(self, refresh: bool = False) -> list[AgentCard]:
        """
        Discover agents by querying the AGENTS list in config.py.
        """

        if not self.agent_cards or refresh:
            agent_cards = []
            for agent_url in self.agent_urls:
                async with httpx.AsyncClient(timeout=httpx.Timeout(10)) as client:
                    try:
                        resolve = A2ACardResolver(
                            httpx_client=client, base_url=agent_url
                        )
                        card = await resolve.get_agent_card()
                        agent_cards.append(card)
                    except AgentCardResolutionError as exc:
                        log(f"Cannot load card from {agent_url}", str(exc))
            self.agent_cards = agent_cards
            self.agents_by_skill = {}
            for card in agent_cards:
                for skill in card.skills:
                    if skill.id not in self.agents_by_skill:
                        self.agents_by_skill[skill.id] = []
                    self.agents_by_skill[skill.id].append(card)
        return self.agent_cards

    async def call_agent(
        self,
        text: str,
        skill: str,
        image: AgentFileTransfer | None = None,
        on_status: OnStatus | None = None,
    ) -> AgentResponse:
        """
        Call an agent with the given message.
        """
        if skill not in self.agents_by_skill:
            await self.discovery(refresh=True)
            if skill not in self.agents_by_skill:
                raise LookupError(f"No agent found for skill `{skill}`")

        agent_card = self.agents_by_skill[skill]
        agent_name = agent_card[0].name.removesuffix(" Agent")
        async with httpx.AsyncClient(timeout=600) as http:
            config = ClientConfig(streaming=True, httpx_client=http)
            client = await create_client(agent=agent_card[0], client_config=config)

            try:
                parts = [new_text_part(text)]
                if image:
                    parts.append(
                        new_raw_part(
                            image.data,
                            media_type=image.media_type,
                            filename=image.filename,
                        )
                    )
                message = new_message(parts, role=Role.ROLE_USER)
                message.metadata.update({"skill": skill})
                request = SendMessageRequest(message=message)
                response = AgentResponse(files=[], text=[], data=[])
                artifacts = []
                async for event in client.send_message(request):
                    match event.WhichOneof("payload"):
                        case "task":
                            task = event.task
                            artifacts.extend(task.artifacts)
                        case "message":
                            artifacts.append(
                                Artifact(
                                    artifact_id=event.message.message_id,
                                    parts=event.message.parts,
                                )
                            )
                        case "status_update":
                            status = event.status_update.status
                            if on_status and status.HasField("message"):
                                status_text = get_message_text(status.message)
                                # A status forwarded from a nested agent already
                                # names its source, so keep that name.
                                if not status_text.startswith("["):
                                    status_text = f"[{agent_name}] {status_text}"
                                await on_status(status_text)
                            if status.state in [
                                TaskState.TASK_STATE_FAILED,
                                TaskState.TASK_STATE_REJECTED,
                            ]:
                                raise RuntimeError(
                                    get_message_text(status.message)
                                    or f"{skill}: {TaskState.Name(status.state)}"
                                )
                        case "artifact_update":
                            artifacts.append(event.artifact_update.artifact)
                for artifact in artifacts:
                    for part in artifact.parts:
                        match part.WhichOneof("content"):
                            case "text":
                                response.text.append(part.text)
                            case "raw":
                                response.files.append(
                                    AgentFileTransfer(
                                        filename=artifact.name
                                        if artifact.name
                                        else artifact.artifact_id,
                                        media_type=part.media_type,
                                        data=part.raw,
                                    )
                                )
                            case "data":
                                response.data.append(MessageToDict(part.data))
                return response
            finally:
                await client.close()
