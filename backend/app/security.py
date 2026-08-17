from enum import Enum
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from .config import get_settings


class Role(str, Enum):
    ANALYST = "ANALYST"
    INCIDENT_COMMANDER = "INCIDENT_COMMANDER"
    AUDITOR = "AUDITOR"
    ADMINISTRATOR = "ADMINISTRATOR"


bearer = HTTPBearer(auto_error=False)


async def current_role(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)) -> Role:
    settings = get_settings()
    if not settings.auth_required:
        return Role.ADMINISTRATOR
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Bearer token required")
    token_roles = {
        settings.analyst_token: Role.ANALYST,
        settings.commander_token: Role.INCIDENT_COMMANDER,
        settings.auditor_token: Role.AUDITOR,
        settings.admin_token: Role.ADMINISTRATOR,
    }
    role = token_roles.get(credentials.credentials)
    if role is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid bearer token")
    return role


def require_roles(*allowed: Role):
    async def dependency(role: Role = Depends(current_role)) -> Role:
        if role not in allowed:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Role is not authorized for this operation")
        return role
    return dependency
