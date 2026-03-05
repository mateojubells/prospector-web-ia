"""
FastAPI dependencies for authentication and shared clients.
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from supabase import Client, create_client

from app.config import settings

security = HTTPBearer()


def get_supabase_admin_client() -> Client:
    """Return a Supabase client authenticated with the SERVICE_KEY (bypasses RLS)."""
    return create_client(settings.supabase_url, settings.supabase_service_key)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> dict:
    """
    Validate the JWT Bearer token via Supabase Auth and return the user object.
    Raises 401 if the token is invalid or expired.
    """
    token = credentials.credentials
    try:
        client: Client = create_client(settings.supabase_url, settings.supabase_anon_key)
        user_response = client.auth.get_user(token)
        if user_response is None or user_response.user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired token",
            )
        return {
            "id": str(user_response.user.id),
            "email": user_response.user.email,
            "token": token,
        }
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Authentication failed: {str(exc)}",
        ) from exc


def get_user_supabase_client(token: str) -> Client:
    """
    Return a Supabase client that operates with the user's JWT
    so that Row Level Security is respected.
    """
    client: Client = create_client(settings.supabase_url, settings.supabase_anon_key)
    client.auth.set_session(access_token=token, refresh_token="")
    client.postgrest.auth(token)
    return client
