from mcp.server import MCPServer

from mcp.server.mcpserver import Context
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
        @self.server.tools
        async def ask_pip(
            userInput: str,
            ctx: Context,
            conversationId: int | None = None,
            language: Literal["en", "de"] = "en",
        ) -> dict[str, str | int]:
        try:
                currentUser = await self.mcpCurrentUser.resolveCurrentUser(ctx.headers)
                resolvedConversationId = (
                    conversationId
                    if conversationId is not None
                    else int(time.time() * 1000)
                )
                result = await self.mediator.send(
                    ChatCommand(
                        resolvedConversationId,
                        UserRequest(userInput=userInput, language=language),
                        currentUser.id,
                    )
                )
                return {
                    "conversationId": resolvedConversationId,
                    "response": result.response,
                }
            except (InvalidSessionException, UserNotFoundException) as error:
                return {"error": str(error)}
            except (ValidationError, InvalidUserInputException):
                return {"error": "userInput is invalid"}
            except ConversationForbiddenException:
                return {"error": "Conversation does not belong to the current user"} 
        