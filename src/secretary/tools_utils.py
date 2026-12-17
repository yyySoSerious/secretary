import asyncio
import os
from contextlib import AsyncExitStack
import requests
import wikipedia
from dotenv import load_dotenv
from langchain_community.tools import GoogleSerperRun, WikipediaQueryRun
from langchain_community.utilities import GoogleSerperAPIWrapper, WikipediaAPIWrapper
from langchain_core.tools import tool
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.tools import load_mcp_tools

load_dotenv(override=True)
wikipedia.set_user_agent("secretary-app (https://github.com/yyySoSerious)")
pushover_user_key = os.getenv("PUSHOVER_USER_KEY")
pushover_token_key = os.getenv("PUSHOVER_TOKEN_KEY")
pushover_api_url = "https://api.pushover.net/1/messages.json"

@tool
def send_push_notification(message: str) -> str:
    """Send a push notification using Pushover API."""
    payload = {
        "token": pushover_token_key,
        "user": pushover_user_key,
        "message": message
    }
    response = requests.post(pushover_api_url, data=payload)
    response.raise_for_status()
    return "Push notification sent successfully."

@tool
def request_human_help(instructions: str) -> str:
    """Ask the user to do something in the browser window that you cannot do yourself,
    such as logging into a site, passing a captcha or approving two-factor authentication.
    Explain exactly what you need the user to do. The run pauses until they have done it."""
    return f"The user was provided the following instructions: {instructions}. " \
           f"\n\nThey have completed it. Continue with the task."

def mcp_connections(sandbox: str) -> dict:
    """Return MCP connections configuration."""
    return {
        "playwright": {
            "transport": "stdio",
            "command": "npx",
            "args": ["-y", "@playwright/mcp@latest", "--isolated"],
        },
        "filesystem": {
            "transport": "stdio",
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-filesystem", str(sandbox)],
        },
    }

class McpSessions:
    """Handles starting and stopping MCP sessions and aggregates tools from all sessions. """
    def __init__(self, connections: dict):
        self.connections = connections
        self.tools = []
        self._stop = asyncio.Event()
        self._loop = asyncio.get_running_loop()
        self._task = self._loop.create_future()

    async def _run(self):
        try:
            client = MultiServerMCPClient(self.connections)
            async with AsyncExitStack() as stack:
                for name in self.connections:
                    session = await stack.enter_async_context(client.session(name))
                    self.tools += await load_mcp_tools(session, server_name=name)
                self._task.set_result(self.tools)
                await self._stop.wait()
        except Exception as e:
            if not self._task.done():
                self._task.set_exception(e)
            raise

    async def start(self) -> list:
        asyncio.create_task(self._run())
        return await self._task

    def stop(self):
        self._loop.call_soon_threadsafe(self._stop.set)

async def get_all_tools(sandbox: str):
    """Return all available tools (MCP tools and other tools) and the session manager."""
    search = GoogleSerperRun(api_wrapper=GoogleSerperAPIWrapper())
    wikipedia_query = WikipediaQueryRun(api_wrapper=WikipediaAPIWrapper())
    sessions = McpSessions(mcp_connections(sandbox))
    mcp_tools = await sessions.start()
    other_tools = [search, send_push_notification, wikipedia_query, request_human_help]
    return mcp_tools + other_tools, sessions

