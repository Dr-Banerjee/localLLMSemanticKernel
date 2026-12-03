from collections.abc import Mapping

from auth.current_user_service import CurrentUserService
from auth.session_token_service import SessionTokenService
from exceptions.invalid_session_exception import InvalidSessionException
from models.user import User

class MCPCurrentUser:
    def __init__(self,
    currentUserService: CurrentUserService,
    sessionTokenService: SessionTokenService) -> None:
        self.currentUserService = currentUserService
        self.sessionTokenService = sessionTokenService

    async def resolveCurrentUser(
        self,
        headers: Mapping[str, str]| None,
    ) -> User:
        sessionToken = self._bearerToken(headers)
        if sessionToken is None:
            raise InvalidSessionException("Session required")

        tokenHash = self.sessionTokenService.hashToken(sessionToken)
        return await self.currentUserService.resolveCurrentUser(tokenHash)

    def _bearerToken(self, headers: Mapping[str, str]| None) -> str| None:
        authorization = (headers or {}).get("authorization")
        if authorization is None:
            return None
        scheme, _, token = authorization.partition(" ")
        token = token.strip()
        if scheme.lower() != "bearer" or not token:
            return None
        return token