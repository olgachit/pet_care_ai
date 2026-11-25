
import json
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Optional, Union

from pydantic import create_model
from mcp.client import Client
from mcp.client.stdio import stdio_client, StdioServerParameters


PROJECT_ROOT = Path(__file__).resolve().parents[2]

SERVER_PATH = (PROJECT_ROOT / "src" / "mcp_server" / "petcare_mcp_server.py")

EXPECTED_TOOLS = {"search_pets_mcp", "get_breed_info_mcp", "search_pet_care_resources_mcp",}

LOG_PATH = Path("/tmp/petcare_mcp_client_stderr.log")


def _python_type(schema):
    """Convert basic JSON Schema types into Python/Pydantic types."""

    if "anyOf" in schema:
        types = [
            _python_type(option)
            for option in schema["anyOf"]
            if option.get("type") != "null"
        ]

        if schema.get("type") == "null" or any(
            option.get("type") == "null"
            for option in schema["anyOf"]
        ):
            return Optional[types[0]] if len(types) == 1 else Union[
                tuple(types + [type(None)])
            ]

        return Union[tuple(types)]

    schema_type = schema.get("type")

    type_mapping = {
        "string": str,
        "integer": int,
        "number": float,
        "boolean": bool,
        "object": dict[str, Any],
        "array": list[Any],
    }

    return type_mapping.get(schema_type, Any)


def _build_args_schema(tool):
    """Build a Pydantic model from an official MCP tool input schema."""

    schema = tool.input_schema
    properties = schema.get("properties", {})
    required = set(schema.get("required", []))

    fields = {}

    for name, property_schema in properties.items():
        python_type = _python_type(property_schema)

        if "default" in property_schema:
            default = property_schema["default"]
        elif name in required:
            default = ...
        else:
            default = None

            if type(None) not in getattr(python_type, "__args__", ()):
                python_type = Optional[python_type]

        fields[name] = (python_type, default)

    model_name = f"{tool.name}Arguments"

    return create_model(
        model_name,
        __config__={"extra": "forbid"},
        **fields,
    )


class OfficialMCPTool:
    """Small LangChain-compatible wrapper around an official SDK v2 tool."""

    def __init__(self, tool, client):
        self.name = tool.name
        self.description = tool.description or ""
        self.args_schema = _build_args_schema(tool)
        self._client = client

    async def ainvoke(self, arguments):
        """Execute the tool through the official MCP SDK v2 client."""

        result = await self._client.call_tool(
            self.name,
            arguments,
        )

        if result.is_error:
            error_text = "\n".join(
                item.text
                for item in result.content
                if hasattr(item, "text")
            )
            raise RuntimeError(
                f"MCP tool {self.name} failed: {error_text}"
            )

        text_parts = [
            item.text
            for item in result.content
            if hasattr(item, "text")
        ]

        if len(text_parts) == 1:
            try:
                return json.loads(text_parts[0])
            except json.JSONDecodeError:
                return text_parts[0]

        if text_parts:
            return text_parts

        return getattr(result, "structuredContent", None)


@asynccontextmanager
async def petcare_mcp_session():
    """Open the PetCare MCP server using the official Python SDK v2."""

    if not SERVER_PATH.is_file():
        raise FileNotFoundError(
            f"PetCare MCP server not found: {SERVER_PATH}"
        )

    server_params = StdioServerParameters(
        command=os.sys.executable,
        args=[str(SERVER_PATH)],
        cwd=str(PROJECT_ROOT),
        env=os.environ.copy(),
    )

    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

    with LOG_PATH.open("a", encoding="utf-8") as log_file:
        transport = stdio_client(
            server_params,
            errlog=log_file,
        )

        async with Client(transport) as client:
            result = await client.list_tools()

            tools_by_name = {
                tool.name: OfficialMCPTool(tool, client)
                for tool in result.tools
            }

            missing_tools = EXPECTED_TOOLS - set(tools_by_name)

            if missing_tools:
                raise RuntimeError(f"Missing expected MCP tools: {sorted(missing_tools)}")

            yield client, tools_by_name
