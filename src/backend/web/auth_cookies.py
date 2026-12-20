from flask import current_app, request


def cookie_auth():
    # A custom header requires a CORS preflight for cross-origin requests.
    return request.headers.get("X-Auth-Mode") == "cookie"


def set_tokens(response, tokens=None):
    root = request.script_root
    for name, path, lifetime in (
        ("access_token", "/", "JWT_ACCESS_TOKEN_EXPIRES"),
        ("refresh_token", "/auth/refresh", "JWT_REFRESH_TOKEN_EXPIRES"),
    ):
        response.set_cookie(
            name,
            getattr(tokens, name) if tokens else "",
            max_age=current_app.config[lifetime] if tokens else 0,
            path=root + path,
            httponly=True,
            secure=request.is_secure or current_app.config["SESSION_COOKIE_SECURE"],
            samesite="Strict",
        )
    response.cache_control.no_store = True
    return response
