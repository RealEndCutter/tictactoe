import os
from datetime import timedelta

from flask import Flask
from flask_jwt_extended import JWTManager
from werkzeug.middleware.proxy_fix import ProxyFix

from backend.domain.service.auth_service import AuthService
from backend.domain.service.game_service import GameService
from backend.domain.service.user_service import UserService
from backend.web.error_handlers import register_error_handlers
from backend.web.game_socket import register_game_socket
from backend.web.route.auth_route import create_auth_blueprint
from backend.web.route.game_route import create_game_blueprint
from backend.web.route.page_route import create_page_blueprint
from backend.web.route.user_route import create_user_blueprint
from backend.web.user_authenticator import UserAuthenticator


def create_app(game_srv: GameService, auth_srv: AuthService, user_srv: UserService) -> Flask:
    app = Flask(__name__, static_folder=None, template_folder=None)

    secret = os.getenv("JWT_SECRET_KEY", "")
    if len(secret.encode()) < 32:
        raise RuntimeError(
            "Set JWT_SECRET_KEY to the same random secret (at least 32 bytes) for every worker"
        )
    app.config["JWT_SECRET_KEY"] = secret
    app.config["JWT_ALGORITHM"] = "HS256"
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(minutes=15)
    app.config["JWT_REFRESH_TOKEN_EXPIRES"] = timedelta(days=7)
    app.config["SESSION_COOKIE_SECURE"] = os.getenv("SESSION_COOKIE_SECURE") == "1"
    app.config["MAX_CONTENT_LENGTH"] = 16 * 1024
    app.config["WS_MAX_CONNECTIONS_PER_USER"] = int(os.getenv("WS_MAX_CONNECTIONS_PER_USER", "5"))
    if app.config["WS_MAX_CONNECTIONS_PER_USER"] < 1:
        raise ValueError("WS_MAX_CONNECTIONS_PER_USER must be positive")

    JWTManager(app)

    proxy_hops = int(os.getenv("TRUSTED_PROXY_HOPS", "0"))
    if proxy_hops > 0:
        app.wsgi_app = ProxyFix(
            app.wsgi_app,
            x_for=proxy_hops,
            x_proto=proxy_hops,
            x_host=proxy_hops,
            x_prefix=proxy_hops,
        )

    register_error_handlers(app)

    require_auth = UserAuthenticator(auth_srv).require_auth

    app.register_blueprint(create_auth_blueprint(auth_srv, require_auth))
    app.register_blueprint(create_game_blueprint(game_srv, require_auth))
    app.register_blueprint(create_user_blueprint(user_srv, require_auth))
    app.register_blueprint(create_page_blueprint())
    register_game_socket(app, game_srv, auth_srv)

    return app
