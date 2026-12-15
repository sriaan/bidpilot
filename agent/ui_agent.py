import os
import sys
import asyncio
from pathlib import Path
from contextlib import AsyncExitStack

from dotenv import load_dotenv
from google import genai
from google.genai import types
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

load_dotenv()

os.environ.setdefault("GOOGLE_GENAI_HTTP_CLIENT", "httpx")

BASE_DIR = Path(__file__).resolve().parent.parent

# 5 MCP Servers / 8 Tools
SERVER_CONFIGS = {
    "pricing": StdioServerParameters(
        command=sys.executable,
        args=[str(BASE_DIR / "mcp_servers" / "pricing_server.py")],
        stderr_to_stdout=False,
    ),
    "crm": StdioServerParameters(
        command=sys.executable,
        args=[str(BASE_DIR / "mcp_servers" / "crm_server.py")],
        stderr_to_stdout=False,
    ),
    "knowledge": StdioServerParameters(
        command=sys.executable,
        args=[str(BASE_DIR / "mcp_servers" / "knowledge_server.py")],
        stderr_to_stdout=False,
    ),
    "operations": StdioServerParameters(
        command=sys.executable,
        args=[str(BASE_DIR / "mcp_servers" / "operations_server.py")],
        stderr_to_stdout=False,
    ),
    "market_data": StdioServerParameters(
        command=sys.executable,
        args=[str(BASE_DIR / "mcp_servers" / "market_data_server.py")],
        stderr_to_stdout=False,
    ),
}


def _unwrap_error(exc: BaseException) -> str:
    parts = []
    if hasattr(exc, "exceptions"):
        for sub in exc.exceptions:
            parts.append(_unwrap_error(sub))
    else:
        parts.append(f"{type(exc).__name__}: {exc}")
    return " | ".join(parts)


def _generate_content_sync(api_key: str, model: str, contents, config):
    """
    Synchronous Gemini call executed in a worker thread.
    Uses a 5-minute timeout and automatic retries for 504 DEADLINE_EXCEEDED.
    """
    retry_options = types.HttpRetryOptions(
        initial_delay=2.0,      # Wait 2 seconds before the first retry
        attempts=5,             # Retry up to 5 times
        exp_base=2,             # Exponential backoff: 2s, 4s, 8s, 16s...
        max_delay=60.0,         # Cap the delay at 60 seconds
        http_status_codes=[429, 500, 502, 503, 504],  # Retry on these errors
    )

    http_options = types.HttpOptions(
        timeout=300000,         # 5 minutes in milliseconds
        retry_options=retry_options,
    )

    client = genai.Client(
        api_key=api_key,
        http_options=http_options,
    )
    return client.models.generate_content(
        model=model,
        contents=contents,
        config=config,
    )


async def run_agent_for_ui(user_prompt: str, history: list = None):
    logs = []
    api_key = os.environ.get("GEMINI_API_KEY")

    async with AsyncExitStack() as exit_stack:
        sessions = {}
        logs.append("🔌 Connecting to MCP servers...")

        try:
            for name, params in SERVER_CONFIGS.items():
                stdio_transport = stdio_client(params)
                read, write = await exit_stack.enter_async_context(stdio_transport)
                session = ClientSession(read, write)
                await exit_stack.enter_async_context(session)
                await session.initialize()
                sessions[name] = session
                logs.append(f"✅ Connected: {name}")
        except BaseException as conn_exc:
            real = _unwrap_error(conn_exc)
            logs.append(f"❌ MCP startup failed: {real}")
            return logs, f"MCP server startup failed: {real}"

        try:
            all_tools = []
            for name, session in sessions.items():
                mcp_tools = await session.list_tools()
                for tool in mcp_tools.tools:
                    all_tools.append(tool)

            logs.append(f"🛠️ Discovered {len(all_tools)} tools from MCP servers.")

            function_declarations = [
                types.FunctionDeclaration(
                    name=tool.name,
                    description=tool.description,
                    parameters=tool.input_schema,
                )
                for tool in all_tools
            ]
            gemini_tools = [types.Tool(function_declarations=function_declarations)]

            system_instruction = """
You are BidPilot, an elite pre-sales and account management AI assistant.

Choose the workflow based on the user's question:

WORKFLOW A — INTERNAL / SYNTHETIC CLIENTS (e.g., Cyberdyne Systems, Gringotts Bank, Initech, Northstar Networks):
1. Call 'get_client_profile' to get 'client_id', 'annual_revenue', and 'risk_level'.
2. Calculate 'volume_band': <50,000,000 = SMB; 50,000,000-250,000,000 = MID; >250,000,000 = ENTERPRISE.
3. Call 'get_pricing_rule' using industry, contract years, and volume band.
4. Call 'get_overdue_invoices' using 'client_id'.
5. Call 'get_critical_tickets' using 'client_id' (when relevant).
6. Call 'get_delayed_projects' using 'client_id' (when relevant).
7. Call 'search_past_proposals' using the client's name for historical context/pain points.

WORKFLOW B — REAL PUBLIC COMPANIES (e.g., Microsoft, Apple, Tesla, Nvidia):
1. Call 'get_public_company_financials' with company name or ticker.
2. If multiple matches are returned, ask the user to clarify.
3. Use the real SEC data returned.

WORKFLOW C — COUNTRY / MACRO RISK:
1. Call 'get_country_risk_indicators' with the country name or ISO code.

CRITICAL GUARDRAILS:
- NEVER merge synthetic CRM clients (Gringotts Bank, Cyberdyne Systems, Stark Utilities, Initech, etc.) with real SEC public company data. They are separate universes.
- If the user asks for SEC data on a synthetic client, state clearly that it is a private/synthetic account and not listed on SEC EDGAR.
- If 'annual_revenue' is missing, DO NOT guess the volume band; ask the user.
- If 'get_client_profile' returns multiple matches, STOP and ask the user to clarify.
- If a tool returns "No records found" or "not found", state that clearly. Do NOT invent facts or numbers.
"""

            chat_history = [
                types.Content(role="user", parts=[types.Part(text=system_instruction)]),
                types.Content(
                    role="model",
                    parts=[types.Part(text="Understood. I will follow these workflows and guardrails.")],
                ),
            ]

            if history:
                for msg in history:
                    content = str(msg.get("content", "")).strip()
                    if not content or "I encountered an error" in content:
                        continue
                    role = "user" if msg.get("role") == "user" else "model"
                    chat_history.append(
                        types.Content(role=role, parts=[types.Part(text=content)])
                    )

            chat_history.append(
                types.Content(role="user", parts=[types.Part(text=user_prompt)])
            )

            logs.append("🧠 Sending prompt to Gemini...")

            config = types.GenerateContentConfig(tools=gemini_tools)

            # Run sync Gemini call in worker thread
            response = await asyncio.to_thread(
                _generate_content_sync,
                api_key,
                "gemini-3.5-flash-lite",
                chat_history,
                config,
            )

            max_iterations = 10
            iteration = 0

            while response.function_calls and iteration < max_iterations:
                iteration += 1
                chat_history.append(response.candidates[0].content)

                function_response_parts = []

                for tool_call in response.function_calls:
                    tool_name = tool_call.name
                    tool_args = tool_call.args

                    logs.append(f"🤖 Agent decided to call: {tool_name}")
                    logs.append(f"   Arguments: {tool_args}")

                    tool_result = None
                    for session in sessions.values():
                        try:
                            available_tools = await session.list_tools()
                            if tool_name in [t.name for t in available_tools.tools]:
                                result = await session.call_tool(
                                    tool_name, arguments=tool_args
                                )
                                tool_result = result.content[0].text
                                logs.append(f"✅ Tool returned: {tool_result[:250]}...")
                                break
                        except Exception as exc:
                            logs.append(f"⚠️ Tool error ({tool_name}): {exc}")
                            continue

                    if tool_result is not None:
                        function_response_parts.append(
                            types.Part.from_function_response(
                                name=tool_name,
                                response={"result": tool_result},
                            )
                        )
                    else:
                        logs.append(f"⚠️ Tool '{tool_name}' not found.")
                        function_response_parts.append(
                            types.Part.from_function_response(
                                name=tool_name,
                                response={"result": f"Tool '{tool_name}' not found or failed."},
                            )
                        )

                chat_history.append(
                    types.Content(role="user", parts=function_response_parts)
                )

                logs.append("🔄 Synthesizing final answer...")

                # Run sync Gemini call in worker thread
                response = await asyncio.to_thread(
                    _generate_content_sync,
                    api_key,
                    "gemini-3.5-flash-lite",
                    chat_history,
                    config,
                )

            return logs, response.text

        except BaseException as exc:
            real = _unwrap_error(exc)
            logs.append(f"❌ Agent error: {real}")
            return logs, f"Agent execution failed: {real}"

        finally:
            logs.append("🔌 Closing MCP server connections...")