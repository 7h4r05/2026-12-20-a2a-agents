import uvicorn

from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from a2a.server.agent_execution import AgentExecutor
from a2a.types import AgentCard
from starlette.applications import Starlette
from urllib.parse import urlparse


def run_server(
    agent_card: AgentCard,
    executor: AgentExecutor,
    extended_agent_card: AgentCard | None = None,
) -> None:
    """
    Creates a Starlette server with the given agent card.
    """
    request_handler = DefaultRequestHandler(
        agent_executor=executor,
        task_store=InMemoryTaskStore(),
        agent_card=agent_card,
        extended_agent_card=extended_agent_card,
    )
    routes = [
        *create_agent_card_routes(agent_card),
        *create_jsonrpc_routes(request_handler, "/"),
    ]

    app = Starlette(routes=routes)
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=urlparse(agent_card.supported_interfaces[0].url).port,
        log_level="warning",
    )
