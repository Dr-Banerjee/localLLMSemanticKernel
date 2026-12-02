from mcp.server import MCPServer

from mcp_adapter.mcp_current_user import MCPCurrentUser
from utils.mediator import Mediator

class PipMCPAdapter:
    def __init__(self,
                 mediator: Mediator,
                 mcpCurrentUser: MCPCurrentUser) -> None:
        self.mediator = mediator
        self.mcpCurrentUser = mcpCurrentUser
        self.server = MCPServer(
            "Pip",
            instructions = (
                "Pip explains idioms to children. "
                "Use these tools to ask Pip about a saying, "
                "list saved conversations, and read a conversation."
            ),            
        )
        self._registerTools()

    def _registerTools(self) -> None:
        pass