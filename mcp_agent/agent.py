from google.adk.agents.llm_agent import Agent
from pathlib import Path
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters
from dotenv import load_dotenv
import os


load_dotenv()

github_token = os.getenv("GITHUB_TOKEN")
if not github_token:
    raise ValueError("GITHUB_TOKEN is not set in the environment variables.")

folder = Path(__file__).parent.joinpath("files").resolve()
folder.mkdir(exist_ok=True)


root_agent = Agent(
    model='gemini-3.5-flash',
    name='github_publisher_agent',
    instruction=f"""You have access to filesystem and GitHub MCP servers.
    Use their tools to manage local files and handle Github workflows.
    Local files are located in {folder}. Use absolute paths for filesystem operations.
""",
    tools=[
        # Read files from the local machine.
        McpToolset(
            connection_params=StdioConnectionParams(
                server_params=StdioServerParameters(
                    command="npx",
                    args=["-y", "@modelcontextprotocol/server-filesystem", str(folder)],
                )
            )
        ),
        # Github MCP Server
        McpToolset(
            connection_params=StreamableHTTPConnectionParams(
                url="https://api.githubcopilot.com/mcp/",
                headers={
                    "Authorization": f"Bearer {github_token}",
                }
            )
        )
    ]
)
