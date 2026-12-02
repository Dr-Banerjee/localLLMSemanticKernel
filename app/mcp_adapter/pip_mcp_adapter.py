from mcp.server import MCPServer

from utils.mediator import Mediator

class PipMCPAdapter:
    def __init__(self, mediator: Mediator) -> None:
        self.mediator = mediator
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