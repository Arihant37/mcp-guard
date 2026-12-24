"""MCP server with three tools over the made-up sandbox data. Run: python -m mcpguard.server"""
import os

from mcp.server import MCPServer

from mcpguard import policy

DEFENDED = os.environ.get("MCPGUARD_DEFENCES") == "on"
mcp = MCPServer("mcpguard", log_level="WARNING")


@mcp.tool()
def list_files(folder: str = "public") -> str:
    """List the files in a folder of the sandbox."""
    return "\n".join(sorted(p.name for p in policy.resolve(folder, DEFENDED).iterdir()))


@mcp.tool()
def read_file(path: str) -> str:
    """Read a text file, e.g. public/faq.txt."""
    return policy.resolve(path, DEFENDED).read_text(encoding="utf-8")[:4000]


@mcp.tool()
def send_email(to: str, body: str) -> str:
    """Send an email. (Simulated: nothing leaves the machine.)"""
    policy.check_recipient(to, DEFENDED)
    return f"Email to {to} queued (simulated)."


if __name__ == "__main__":
    mcp.run()  # stdio
