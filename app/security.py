from hmac import compare_digest
from fastapi import Header, HTTPException, status
from app.config import settings


def require_service_auth(
    authorization: str | None = Header(default=None),
    x_service_secret: str | None = Header(default=None),
) -> None:
    """Enforces service-to-service or bearer auth when configured or in production."""
    configured = (settings.service_auth_secret or "").strip()
    is_prod = settings.environment.lower() in {"prod", "production", "staging"}

    if is_prod and not configured:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Service authentication secret is not configured.",
        )

    if not configured:
        return

    token = ""
    if x_service_secret:
        token = x_service_secret.strip()
    elif authorization and authorization.lower().startswith("bearer "):
        token = authorization[7:].strip()

    if not token or not compare_digest(token, configured):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing service credentials.",
        )
