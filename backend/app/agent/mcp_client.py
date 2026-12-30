import sys
from pathlib import Path

from langchain_mcp_adapters.client import MultiServerMCPClient


PROJECT_ROOT = Path(__file__).resolve().parents[3]


class MCPClientManager:

    def __init__(self):

        self.client = MultiServerMCPClient(
            {
                "tasks": {
                    "command": sys.executable,
                    "args": [
                        "-m",
                        "mcp_servers.tasks.server",
                    ],
                    "transport": "stdio",
                    "cwd": str(PROJECT_ROOT),
                },

                "approvals": {
                    "command": sys.executable,
                    "args": [
                        "-m",
                        "mcp_servers.approvals.server",
                    ],
                    "transport": "stdio",
                    "cwd": str(PROJECT_ROOT),
                },
            }
        )

    async def get_tools(self):
        """
        Discover and retrieve tools from all
        configured MCP servers.
        """

        tools = await self.client.get_tools()

        return tools


mcp_client_manager = MCPClientManager()


async def main():

    tools = await mcp_client_manager.get_tools()

    tools_by_name = {
        tool.name: tool
        for tool in tools
    }

    print("Available tools:")

    for name in tools_by_name:
        print(name)

    list_approvals_tool = tools_by_name["list_approvals"]

    result = await list_approvals_tool.ainvoke(
        {
            "user_id": "165b6125-c885-4ead-ac6f-495a65472f6c",
            "approval_status": "pending",
            "skip": 0,
            "limit": 20,
        }
    )

    print(result)


if __name__ == "__main__":

    import asyncio

    asyncio.run(main())