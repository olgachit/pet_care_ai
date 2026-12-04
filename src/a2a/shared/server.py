"""Shared Starlette server factory for PetCare A2A agents."""
from contextlib import asynccontextmanager

from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.middleware.trustedhost import TrustedHostMiddleware
from starlette.requests import Request
from starlette.responses import PlainTextResponse

from a2a.server.request_handlers.default_request_handler_v2 import DefaultRequestHandlerV2
from a2a.server.tasks.inmemory_task_store import InMemoryTaskStore
from a2a.server.routes.jsonrpc_routes import create_jsonrpc_routes
from a2a.server.routes.agent_card_routes import create_agent_card_routes


class LocalAgentAccess:
    """Keep A2A endpoints available to local native clients only."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            request = Request(scope)

            if (
                request.client is None
                or request.client.host not in {"127.0.0.1", "::1"}
                or "origin" in request.headers
            ):
                await PlainTextResponse(
                    "Forbidden",
                    status_code=403,
                )(scope, receive, send)
                return

        await self.app(scope, receive, send)


def create_agent_app(agent_card, agent_executor):
    """Create a secured Starlette application for an A2A specialist."""

    request_handler = DefaultRequestHandlerV2(
        agent_executor=agent_executor,
        task_store=InMemoryTaskStore(),
        agent_card=agent_card,
    )

    @asynccontextmanager
    async def lifespan(app):
        yield
        await request_handler.aclose()

    routes = [
        *create_agent_card_routes(agent_card),
        *create_jsonrpc_routes(request_handler, "/"),
    ]

    middleware = [
        Middleware(LocalAgentAccess),
        Middleware(
            TrustedHostMiddleware,
            allowed_hosts=["127.0.0.1", "localhost"],
        ),
    ]

    return Starlette(
        routes=routes,
        middleware=middleware,
        lifespan=lifespan,
    )
