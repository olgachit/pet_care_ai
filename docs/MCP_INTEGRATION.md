# PetCare AI – MCP Integration

This document describes the Model Context Protocol (MCP) implementation in PetCare AI, including the server, client, available tools, Groq agent integration, and testing.

---

## 1. Overview

PetCare AI uses MCP to expose selected pet-care capabilities through a reusable MCP server.

The server allows MCP-compatible clients to discover and use PetCare AI tools without depending directly on the application's Streamlit interface.

The implementation was completed as part of **Sprint 2**.

The integration uses:

- **Python MCP SDK v2** – creates and runs the MCP server.
- **LangChain MCPAdapter** – connects the application to the MCP server and converts discovered tools into LangChain-compatible tools.
- **Groq agent** – selects and invokes tools during conversations.
- **stdio transport** – communication between the local MCP client and server.

The MCP server wraps existing PetCare AI tools rather than duplicating their business logic.

---

## 2. Architecture

The following diagram shows how the Streamlit application, Groq agent, MCP client, and MCP server work together.

```mermaid
flowchart TD
    A[Streamlit Application] --> B[Groq Agent]
    B --> C{Tool Needed?}

    C -->|No| D[Generate Direct Response]
    C -->|Yes| E[Tool Selection]

    E --> F[Agent Tool Registry]
    F --> Q[MCP Tools]
    F --> R[Local LangChain Tool]

    Q --> G[MCPAdapter Client]
    G <-->|stdio| H[PetCare AI MCP Server]

    H --> I[search_pets_mcp]
    H --> J[get_breed_info_mcp]
    H --> K[search_pet_care_resources_mcp]

    I --> L[Existing PetCare Services]
    J --> L
    K --> M[Tavily Provider]

    R --> N[create_care_plan_tool]

    L --> O[Tool Results]
    M --> O
    N --> O

    O --> B
    B --> P[Generate Final Response]
    D --> P
    P --> A

    classDef app fill:#EAF3FF,stroke:#8BB8E8,color:#24476B;
    classDef agent fill:#F0EAFE,stroke:#B29AE8,color:#49366F;
    classDef server fill:#E5F5ED,stroke:#83C5A1,color:#24583B;
    classDef external fill:#FFF3E0,stroke:#E5B378,color:#6E471B;
    classDef tools fill:#FCEAF1,stroke:#D99AB5,color:#713B53;
    classDef tools fill:#F7FFE3,stroke:#9CC66B,color:#355E1B;
    classDef client fill:#F1F5F9,stroke:#94A3B8,color:#334155;

    classDef app fill:#EAF3FF,stroke:#8BB8E8,color:#24476B;
    classDef agent fill:#F0EAFE,stroke:#B29AE8,color:#49366F;
    classDef server fill:#E5F5ED,stroke:#83C5A1,color:#24583B;
    classDef external fill:#FFF3E0,stroke:#E5B378,color:#6E471B;
    classDef tools fill:#F7FFE3,stroke:#9CC66B,color:#355E1B;
    classDef client fill:#F1F5F9,stroke:#94A3B8,color:#334155;
    classDef local fill:#FCEAF1,stroke:#D99AB5,color:#713B53;

    class A app;
    class B,C,D,E,P agent;
    class F,Q,R tools;
    class G client;
    class H server;
    class I,J,K tools;
    class L,M external;
    class N local;
    class O tools;
```

---

## 3. MCP Server

**Location:** `src/mcp_server/petcare_mcp_server.py`

The server is implemented using the official Python MCP SDK v2 and its `MCPServer` class.

Server metadata:

| Property | Value |
|---|---|
| Name | `petcare-ai-mcp-server` |
| Title | PetCare AI MCP Server |
| Version | `1.0.0` |
| Transport | stdio |

The server exposes tools using the SDK's `@mcp.tool()` decorator.

Each MCP tool delegates its work to an existing LangChain tool using `.invoke()`. This keeps the existing business logic and service implementations reusable.

The server runs with:

```python
mcp.run(transport="stdio")
```

**Why stdio?**

The server runs locally as a subprocess managed by the MCP client. The client starts the server when establishing a connection and closes it when the session ends.

No separate server process or HTTP endpoint needs to be started manually.

With stdio transport, standard output is reserved for MCP protocol communication. Diagnostic logging should use standard error rather than printing directly to standard output.

### MCP Server Logging

The MCP server writes diagnostic logs to:

```text
src/mcp_logs/mcp_server.log
```

Logging is configured using Python's `logging` module and a `FileHandler`.

The log records INFO-level and higher events, including:
- MCP server startup.
- Tool invocation activity.
- Relevant diagnostic messages.

Each entry includes a timestamp, log level, logger name, and message.

Logs are also written to `stderr` so that diagnostic output remains separate from MCP protocol communication over `stdout`.

This separation is important when using stdio transport: `stdout` must be reserved for MCP messages and should not contain debugging output.

The log file is useful for troubleshooting server startup and tool execution, especially when the MCP server runs as a subprocess managed by the client.

---

## 4. Available MCP Tools

The server currently exposes three tools.

### 4.1 `search_pets_mcp`

Searches for dog and cat breeds using the existing breed-search functionality.

It wraps the existing `search_pets_tool`, which delegates to `BreedService.search_breeds_report`.

Supported search filters include:

- Species (dog or cat)
- Hypoallergenic preference
- Apartment suitability
- Maximum weight
- Shedding level
- Energy level
- Temperament

Some filters depend on the species and the available breed data. The application should not assume that every filter is supported equally by both providers.

### 4.2 `get_breed_info_mcp`

Retrieves detailed information about a specific breed.

Required arguments:

- `species`
- `name`

It wraps the existing `get_breed_info_tool`, which delegates to `BreedService.get_breed_info`.

The tool returns structured information about the requested breed, including a not-found result when the breed cannot be located.

### 4.3 `search_pet_care_resources_mcp`

Searches approved external pet-care resources.

Required argument:

- `query`

Optional arguments:

- `species`
- `topic`
- `jurisdiction`

The tool wraps the existing `search_pet_care_resources` LangChain tool.

It uses the Tavily provider to search a curated set of approved sources, including:

- `ruokavirasto.fi`
- `avma.org`
- `pdsa.org.uk`
- `icatcare.org`
- `merckvetmanual.com`

Source selection depends on the question. For example, Finnish legal and regulatory questions prioritize the Finnish Food Authority.

Tavily is an external search provider used internally by this tool. It is not a separate MCP server.

The tool normalizes its results into a structured response containing the query, results, result count, and any limitations.

---

## 5. Local Tool: Care Plan Generation

`create_care_plan_tool` remains a local LangChain tool.

It is deliberately not exposed through the MCP server because care-plan generation is part of the application's adoption checklist workflow.

The Groq agent can use this tool alongside the three discovered MCP tools.

This distinction allows PetCare AI to expose reusable capabilities through MCP while keeping application-specific functionality local.

---

## 6. MCP Client

**Location:** `src/mcp_client/petcare_mcp_client.py`

The application uses LangChain's `MCPAdapter` to connect to the local MCP server.

The client identifies the server script using a `pathlib.Path`:

```python
PROJECT_ROOT = Path(__file__).resolve().parents[2]

SERVER_PATH = PROJECT_ROOT / "src" / "mcp_server" / "petcare_mcp_server.py"
```

The connection is managed through an asynchronous context manager:

```python
@asynccontextmanager
async def petcare_mcp_session():
    if not SERVER_PATH.is_file():
        raise FileNotFoundError(
            f"PetCare MCP server not found: {SERVER_PATH}"
        )

    async with MCPAdapter(SERVER_PATH) as adapter:
        tools = await adapter.list_tools()

        tools_by_name = {
            tool.name: tool for tool in tools
        }

        missing_tools = EXPECTED_TOOLS - set(tools_by_name)

        if missing_tools:
            raise RuntimeError(
                f"Missing expected MCP tools: {sorted(missing_tools)}"
            )

        yield adapter, tools_by_name
```

The client:

1. Checks that the server script exists.
2. Starts the MCP connection.
3. Discovers available tools using `adapter.list_tools()`.
4. Verifies that all expected tools are available.
5. Provides the discovered tools to the agent.
6. Closes the connection when the context ends.

The context must remain open while the agent is using the MCP tools. This ensures that the server process and connection remain available during tool execution.

---

## 7. Groq Agent Integration

**Location:** `src/direct_agents/groq_agent.py`

The existing custom Groq tool-calling loop was extended to support MCP tools.

The agent does not use LangChain's `create_agent()`. Instead, it maintains its existing Groq tool-calling workflow.

### Tool discovery and registration

When a conversation is processed:

1. The agent opens a PetCare MCP session.
2. It discovers the available MCP tools.
3. It combines the discovered tools with local tools.
4. It builds a tool registry and converts tool argument schemas into Groq-compatible function schemas.
5. The Groq model receives the available tool definitions.

### Tool execution

MCP tools are asynchronous and are invoked using:

```python
await tool.ainvoke(arguments)
```

The local care-plan tool remains synchronous and uses:

```python
tool.invoke(arguments)
```

The agent handles both execution types within its asynchronous workflow.

### Streamlit compatibility

The Streamlit chat interface uses a synchronous function:

```python
run_groq_agent(...)
```

This function acts as a synchronous wrapper around the asynchronous agent implementation:

```python
return asyncio.run(
    _run_groq_agent_async(...)
)
```

This allows the application to retain its existing synchronous Streamlit interface and streaming response behavior while using asynchronous MCP tool execution internally.

The MCP session remains open throughout the agent's tool-calling workflow and closes when the workflow finishes.

---

## 8. Error Handling and Logging

The integration includes several safeguards:

- The client checks that the server script exists before connecting.
- The client verifies that all expected MCP tools are discovered.
- Tool execution errors are handled by the agent's existing error-handling workflow.
- Groq HTTP 429 responses receive one retry, respecting the `Retry-After` header when available.
- Other errors are not automatically retried.
- Debug logging is opt-in and avoids logging sensitive prompts, profile information, and raw tool results.

The application also distinguishes between failed tool execution and unsuccessful searches, so missing information is not presented as a successful result.

---

## 9. Testing

The MCP integration was tested independently and as part of the complete project test suite.

### MCP connection and discovery

`tests/mcp/test_mcp_connection.py`

Verifies that:

- The local MCP server starts successfully.
- The client connects through `MCPAdapter`.
- All three expected tools are discovered.
- Tool schemas are available.
- The connection closes correctly.

### Groq and MCP integration

`tests/mcp/test_groq_mcp_integration.py`

Verifies the integration between the Groq agent workflow and MCP tool discovery, including tool schema registration.

### MCP tool execution

`tests/mcp/test_groq_mcp_tool_execution.py`

Verifies that the agent can invoke MCP tools through the asynchronous execution workflow.

---

## 10. Dependencies and Configuration

The relevant dependencies are:

```text
mcp==2.3.0
langchain[mcp]>=1.4.0,<2
```

The resource-search functionality also requires:

```env
TAVILY_API_KEY=your_tavily_api_key
```

The Groq agent requires:

```env
GROQ_API_KEY=your_groq_api_key
```

The Cat API integration uses:

```env
CAT_API_KEY=your_cat_api_key
```

Store credentials in the project's environment configuration. Do not commit API keys or `.env` files to the repository.

## 11. Implementation Decisions

The following decisions guide the current implementation:

- Use the official Python MCP SDK for the server.
- Use LangChain's `MCPAdapter` for client integration.
- Use stdio for local server communication.
- Reuse existing LangChain tools and services instead of duplicating business logic.
- Keep care-plan generation as a local application tool.
- Keep the custom Groq tool-calling loop rather than replacing it with a different agent framework.
- Keep the Streamlit-facing agent interface synchronous while handling MCP operations asynchronously.

## 12. Future Improvements

Potential future work includes:

- Exposing additional reusable PetCare AI capabilities through MCP when appropriate.
- Testing the server with additional independent MCP clients.
- Improving integration monitoring and error reporting.
- Expanding automated tests for more tool combinations and failure scenarios.