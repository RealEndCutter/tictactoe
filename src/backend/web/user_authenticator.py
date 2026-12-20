from functools import wraps

from flask import g, request

from backend.domain.service.auth_exceptions import AuthFail
from backend.domain.service.auth_service import AuthService
from backend.web.auth_cookies import cookie_auth


class UserAuthenticator:
    def __init__(self, auth: AuthService):
        self._auth = auth

    def require_auth(self, view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if cookie_auth():
                token = request.cookies.get("access_token")
            else:
                parts = request.headers.get("Authorization", "").split()
                token = parts[1] if len(parts) == 2 and parts[0].lower() == "bearer" else None
            if not token:
                raise AuthFail()

            claims = self._auth.auth_token(token)

            expected = request.headers.get("X-Player-Id")
            if cookie_auth() and expected and expected != str(claims.user_id):
                raise AuthFail()

            g.user_id = claims.user_id
            g.auth_session_id = claims.session_id

            return view(*args, **kwargs)

        return wrapped
