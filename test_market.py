import asyncio
import os
from contextlib import AsyncExitStack
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def test_market_server():
    params = StdioServerParameters(
        command="python",
        args=["mcp_servers/market_data_server.py"]
    )
    async with AsyncExitStack() as stack:
        transport = stdio_client(params)
        read, write = await stack.enter_async_context(transport)
        session = ClientSession(read, write)
        await stack.enter_async_context(session)
        await session.initialize()

        tools = await session.list_tools()
        print("Tools:", [t.name for t in tools.tools])

        print("\n--- Testing SEC: Microsoft ---")
        res1 = await session.call_tool("get_public_company_financials", {"company_name": "Microsoft"})
        print(res1.content[0].text)

        print("\n--- Testing World Bank: India ---")
        res2 = await session.call_tool("get_country_risk_indicators", {"country": "India"})
        print(res2.content[0].text)

        print("\n--- Testing Synthetic Guardrail: Gringotts Bank ---")
        res3 = await session.call_tool("get_public_company_financials", {"company_name": "Gringotts Bank"})
        print(res3.content[0].text)

if __name__ == "__main__":
    asyncio.run(test_market_server())