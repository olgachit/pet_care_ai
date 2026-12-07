import time

from src.database.database_service import save_tool_execution
from src.direct_agents.debug_logging import safe_tool_name


async def execute_shared_tool(
    name,
    arguments,
    tool_registry,
    conversation_id=None,
    validate_schema=False,
    error_max_length=None,
):
    """Execute an approved tool and record its outcome."""

    start_time = time.perf_counter()

    result_data = None
    error_message = None

    tool = tool_registry.get(name)

    if tool is None:
        status = "unknown_tool"
        error_message = "Tool name is not in the approved registry."

    elif not isinstance(arguments, dict):
        status = "invalid_arguments"
        error_message = "Expected a JSON object with named arguments."

    else:
        try:
            if validate_schema:
                validated = tool.args_schema.model_validate(arguments)
                arguments_to_use = validated.model_dump()
            else:
                arguments_to_use = arguments

            if name.endswith("_mcp"):
                result_data = await tool.ainvoke(arguments_to_use)
            else:
                result_data = tool.invoke(arguments_to_use)

            status = "success"

        except Exception as exc:
            status = "tool_error"
            error_message = f"{type(exc).__name__}: {exc}"

            if error_max_length is not None:
                error_message = error_message[:error_max_length]

            print(
                f"Tool error ({safe_tool_name(name)}): "
                f"{type(exc).__name__}"
            )

    execution_time_ms = round(
        (time.perf_counter() - start_time) * 1000
    )

    if conversation_id is not None:
        try:
            save_tool_execution(
                conversation_id=conversation_id,
                tool_name=name,
                arguments=arguments,
                result=result_data,
                status=status,
                error_message=error_message,
                execution_time_ms=execution_time_ms,
            )
        except Exception as exc:
            print(f"Database logging failed: {type(exc).__name__}")

    return {
        "status": status,
        "data": result_data,
        "error": error_message,
        "execution_time_ms": execution_time_ms,
    }
