import time
from typing import Literal

from mcp.server import MCPServer
from mcp.server.mcpserver import Context
from pydantic import ValidationError

from commands.chat_command import ChatCommand
from data_transfer_objects.request import UserRequest
from exceptions.conversation_forbidden_exception import ConversationForbiddenException
from exceptions.invalid_session_exception import InvalidSessionException
from exceptions.invalid_user_input_exception import InvalidUserInputException
from exceptions.user_not_found_exception import UserNotFoundException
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
        @self.server.tool()
        async def ask_pip(
            userInput: str,
            ctx: Context,
            conversationId: int | None = None,
            language: Literal["en", "de"] = "en",
        ) -> dict[str, str | int]:
            """Ask Pip what an idiom means, or continue an existing Pip conversation.

            Omit conversationId to start a new conversation. Pass the returned
            conversationId on later calls to stay on the same chat.
            """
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
