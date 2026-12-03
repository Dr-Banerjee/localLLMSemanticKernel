from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from controllers.challenge_controller import ChallengeController
from controllers.conversations_controller import ConversationsController
from controllers.sessions_controller import SessionsController
from auth.anonymous_session_service import AnonymousSessionService
from auth.current_user_dependency import CurrentUserDependency
from auth.current_user_service import CurrentUserService
from auth.session_token_service import SessionTokenService
from command_handlers.chat_command_handler import ChatCommandHandler
from command_handlers.create_challenge_progress_command_handler import (
    CreateChallengeProgressCommandHandler,
)
from command_handlers.delete_conversation_command_handler import (
    DeleteConversationCommandHandler,
)
from command_handlers.start_challenge_node_command_handler import (
    StartChallengeNodeCommandHandler,
)
from command_handlers.update_challenge_progress_command_handler import (
    UpdateChallengeProgressCommandHandler,
)
from config.settings import Settings
from db.database import Database
from db.unit_of_work_factory import UnitOfWorkFactory
from kernel.semantic_kernel_chat_completion import SemanticKernelChatCompletion
from query_handlers.challenge_progress_query_handler import ChallengeProgressQueryHandler
from query_handlers.conversation_messages_query_handler import ConversationMessagesQueryHandler
from query_handlers.conversation_summaries_query_handler import ConversationSummariesQueryHandler
from query_handlers.open_visited_challenge_node_query_handler import (
    OpenVisitedChallengeNodeQueryHandler,
)
from mcp_adapter.mcp_current_user import MCPCurrentUser
from mcp_adapter.pip_mcp_adapter import PipMCPAdapter
from utils.mediator import Mediator


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with pipMCPAdapter.server.session_manager.run():
        yield


app = FastAPI(lifespan=lifespan)
settings = Settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.corsAllowedOrigins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
database = Database(
    settings.databaseUrl
)
unitOfWorkFactory = UnitOfWorkFactory(database)
chatCompletion = SemanticKernelChatCompletion()
chatCommandHandler = ChatCommandHandler(unitOfWorkFactory, chatCompletion)
conversationSummariesQueryHandler = ConversationSummariesQueryHandler(unitOfWorkFactory)
conversationMessagesQueryHandler = ConversationMessagesQueryHandler(unitOfWorkFactory)
deleteConversationCommandHandler = DeleteConversationCommandHandler(unitOfWorkFactory)
createChallengeProgressCommandHandler = CreateChallengeProgressCommandHandler(
    unitOfWorkFactory
)
updateChallengeProgressCommandHandler = UpdateChallengeProgressCommandHandler(
    unitOfWorkFactory
)
challengeProgressQueryHandler = ChallengeProgressQueryHandler(unitOfWorkFactory)
startChallengeNodeCommandHandler = StartChallengeNodeCommandHandler(unitOfWorkFactory)
openVisitedChallengeNodeQueryHandler = OpenVisitedChallengeNodeQueryHandler(
    unitOfWorkFactory
)
mediator = Mediator(
    chatCommandHandler,
    conversationSummariesQueryHandler,
    conversationMessagesQueryHandler,
    deleteConversationCommandHandler,
    createChallengeProgressCommandHandler,
    updateChallengeProgressCommandHandler,
    challengeProgressQueryHandler,
    startChallengeNodeCommandHandler,
    openVisitedChallengeNodeQueryHandler,
)
sessionTokenService = SessionTokenService()
anonymousSessionService = AnonymousSessionService(
    unitOfWorkFactory,
    sessionTokenService,
    settings,
)
currentUserService = CurrentUserService(
    unitOfWorkFactory
)
currentUserDependency = CurrentUserDependency(
    currentUserService,
    sessionTokenService,
    settings
)

conversationsController = ConversationsController(
    mediator,
    currentUserDependency,
)
sessionsController = SessionsController(
    anonymousSessionService,
    currentUserDependency,
    settings,
)

challengeController = ChallengeController(
    mediator,
    currentUserDependency,
)

mcpCurrentUser = MCPCurrentUser(
    currentUserService,
    sessionTokenService,
)
pipMCPAdapter = PipMCPAdapter(
    mediator,
    mcpCurrentUser,
)

app.include_router(conversationsController.router)
app.include_router(sessionsController.router)
app.include_router(challengeController.router)
app.mount(
    "/mcp",
    pipMCPAdapter.server.streamable_http_app(streamable_http_path="/"),
)
