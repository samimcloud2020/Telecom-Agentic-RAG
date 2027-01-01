import jwt

from datetime import datetime, timedelta, timezone

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Request
)

from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)

from pydantic import BaseModel, Field

from security.users import (
    authenticate_user,
    get_active_user
)

from security.rate_limit import check_rate_limit

from config.settings import (
    JWT_SECRET,
    JWT_ALGORITHM,
    JWT_EXPIRE_MINUTES,
    JWT_ISSUER,
    JWT_AUDIENCE,
    RATE_LIMIT_REQUESTS,
    RATE_LIMIT_WINDOW,
    LOGIN_RATE_LIMIT
)


auth_router = APIRouter(
    prefix="/api/v1/auth",
    tags=["Authentication"]
)

bearer = HTTPBearer(auto_error=False)


class LoginRequest(BaseModel):

    username: str = Field(
        min_length=1,
        max_length=100
    )

    password: str = Field(
        min_length=1,
        max_length=256
    )


def create_token(user):

    now = datetime.now(timezone.utc)

    payload = {
        "sub": user["user_id"],
        "ver": user["token_version"],
        "iat": now,
        "exp": now + timedelta(
            minutes=JWT_EXPIRE_MINUTES
        ),
        "iss": JWT_ISSUER,
        "aud": JWT_AUDIENCE
    }

    return jwt.encode(
        payload,
        JWT_SECRET,
        algorithm=JWT_ALGORITHM
    )


@auth_router.post("/login")
def login(
    body: LoginRequest,
    request: Request
):

    ip = request.client.host

    check_rate_limit(
        f"login:{ip}",
        LOGIN_RATE_LIMIT,
        60
    )

    user = authenticate_user(
        body.username,
        body.password
    )

    if not user:

        raise HTTPException(
            status_code=401,
            detail="Invalid credentials"
        )

    return {
        "access_token": create_token(user),
        "token_type": "bearer",
        "expires_in": JWT_EXPIRE_MINUTES * 60
    }


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None =
        Depends(bearer)
):

    if not credentials:

        raise HTTPException(
            status_code=401,
            detail="Authentication required"
        )

    try:

        payload = jwt.decode(
            credentials.credentials,
            JWT_SECRET,
            algorithms=[JWT_ALGORITHM],
            issuer=JWT_ISSUER,
            audience=JWT_AUDIENCE,
            options={
                "require": [
                    "sub", "exp", "iat",
                    "iss", "aud", "ver"
                ]
            }
        )

    except jwt.InvalidTokenError:

        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    user = get_active_user(payload["sub"])

    if (
        not user
        or user["token_version"] != payload["ver"]
    ):

        raise HTTPException(
            status_code=401,
            detail="Account disabled or token revoked"
        )

    check_rate_limit(
        f"user:{user['user_id']}",
        RATE_LIMIT_REQUESTS,
        RATE_LIMIT_WINDOW
    )

    return user


@auth_router.get("/me")
def current_user(
    user=Depends(get_current_user)
):

    return {
        "user_id": user["user_id"],
        "username": user["username"],
        "access_group": user["access_group"]
    }
