from ipaddress import ip_address
from threading import Lock
from time import monotonic

from flask import Blueprint, g, jsonify, make_response, request
from werkzeug.exceptions import BadRequest, TooManyRequests

from backend.domain.model.jwt_models import JwtRequest, RefreshJwtRequest
from backend.domain.model.sign_up_request import SignUpRequest
from backend.domain.service.auth_service import AuthService
from backend.web.auth_cookies import cookie_auth, set_tokens


def token_response(tokens, status=200):
    if cookie_auth():
        return set_tokens(jsonify(success=True), tokens), status
    return jsonify(tokens), status


def create_auth_blueprint(auth: AuthService, require_auth) -> Blueprint:
    bp = Blueprint("auth", __name__, url_prefix="/auth")
    limits = {"auth.login": 20, "auth.register": 5}
    attempts: dict[tuple[str, str], int] = {}
    attempts_lock = Lock()
    current_minute = int(monotonic() // 60)

    @bp.before_request
    def limit_auth_attempts():
        nonlocal current_minute
        endpoint = request.endpoint
        if request.method != "POST" or endpoint not in limits:
            return

        try:
            address = str(ip_address((request.remote_addr or "").split("%", 1)[0]))
        except ValueError:
            address = ""

        with attempts_lock:
            minute = int(monotonic() // 60)
            if minute != current_minute:
                attempts.clear()
                current_minute = minute
            key = (address, endpoint)
            count = attempts.get(key, 0)
            if count >= limits[endpoint]:
                raise TooManyRequests("Too many attempts. Try again in a minute.", retry_after=60)
            attempts[key] = count + 1

    def read_credentials():
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return None

        login = data.get("login")
        password = data.get("password")

        if (
            not isinstance(login, str)
            or not login.strip()
            or not login.isascii()
            or "\x00" in login
            or len(login) > 128
            or not isinstance(password, str)
            or not password
            or len(password) > 256
        ):
            return None
        try:
            password.encode("utf-8")
        except UnicodeEncodeError:
            return None
        return login, password

    def require_credentials() -> tuple[str, str]:
        credentials = read_credentials()
        if credentials is None:
            raise BadRequest("Expected a login (up to 128 characters) and password (up to 256)")

        return credentials

    @bp.post("/sign-up")
    def register():
        response = auth.sign_up(SignUpRequest(*require_credentials()))
        return token_response(response, 201)

    @bp.post("/sign-in")
    def login():
        response = auth.sign_in(JwtRequest(*require_credentials()))
        return token_response(response)

    @bp.post("/refresh")
    @bp.post("/refresh-token")
    def refresh():
        token = (
            request.cookies.get("refresh_token")
            if cookie_auth()
            else request.headers.get("RefreshToken")
        )
        response = auth.refresh(RefreshJwtRequest(token))
        return token_response(response)

    @bp.post("/logout")
    @require_auth
    def logout():
        auth.sign_out(g.auth_session_id)
        response = make_response("", 204)
        return set_tokens(response) if cookie_auth() else response

    return bp
