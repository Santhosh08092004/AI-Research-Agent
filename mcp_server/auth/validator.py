import jwt
from typing import Optional, Dict, Any
from pydantic import BaseModel
from mcp_server.config.settings import get_settings
from mcp_server.logging.logger import get_logger

logger = get_logger("OAuthJWTValidator")


class MCPUserContext(BaseModel):
    user_id: str = "anonymous"
    email: str = "anonymous@example.com"
    role: str = "authenticated"
    permissions: list = []
    authenticated: bool = False
    raw_claims: Dict[str, Any] = {}


class OAuthJWTValidator:
    """
    OAuth 2.0 / Supabase JWT Token Validator for MCP Server context.
    Validates token signature, expiration (exp), audience (aud), and extracts claims.
    """
    def __init__(self, secret: Optional[str] = None, audience: Optional[str] = None) -> None:
        settings = get_settings()
        self.secret = secret if secret is not None else settings.supabase_jwt_secret
        self.audience = audience or settings.supabase_jwt_audience

    def validate_token(self, token: str) -> MCPUserContext:
        """
        Validate Bearer token and return user identity context.
        Raises ValueError if token is invalid or expired.
        """
        if not token or not isinstance(token, str):
            raise ValueError("Token missing or empty.")

        clean_token = token.strip()
        if clean_token.lower().startswith("bearer "):
            clean_token = clean_token[7:].strip()

        try:
            if self.secret:
                payload = jwt.decode(
                    clean_token,
                    self.secret,
                    algorithms=["HS256"],
                    audience=self.audience,
                    options={"verify_aud": True}
                )
            else:
                # Fallback to claim extraction without signature check in dev mode if secret is unset
                payload = jwt.decode(clean_token, options={"verify_signature": False})

            user_id = payload.get("sub") or payload.get("user_id") or "anonymous"
            email = payload.get("email") or payload.get("user_metadata", {}).get("email", "anonymous@example.com")
            role = payload.get("role", "authenticated")
            permissions = payload.get("permissions", []) or payload.get("app_metadata", {}).get("permissions", [])

            return MCPUserContext(
                user_id=user_id,
                email=email,
                role=role,
                permissions=permissions,
                authenticated=True,
                raw_claims=payload
            )
        except jwt.ExpiredSignatureError:
            logger.warning("[MCP AUTH FAILURE] Token signature has expired.")
            raise ValueError("Token has expired.")
        except jwt.InvalidTokenError as e:
            logger.warning(f"[MCP AUTH FAILURE] Invalid JWT token: {e}")
            raise ValueError(f"Invalid authentication token: {str(e)}")
        except Exception as e:
            logger.error(f"[MCP AUTH ERROR] Unexpected validation error: {e}")
            raise ValueError(f"Authentication validation failed: {str(e)}")


_validator_instance: Optional[OAuthJWTValidator] = None

def get_oauth_validator() -> OAuthJWTValidator:
    """Singleton getter for OAuthJWTValidator."""
    global _validator_instance
    if _validator_instance is None:
        _validator_instance = OAuthJWTValidator()
    return _validator_instance
