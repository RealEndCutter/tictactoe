from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException, RequestEntityTooLarge

from backend.domain.service.auth_exceptions import AuthFail
from backend.domain.service.exceptions import (
    GameError,
    GameNotFoundError,
    InvalidBoardError,
    InvalidPlayer,
    PlayerNotFoundError,
)
from backend.web.auth_cookies import cookie_auth, set_tokens


def register_error_handlers(app: Flask) -> None:
    @app.errorhandler(GameError)
    def game_error(error):
        if isinstance(error, InvalidBoardError):
            return jsonify(error=str(error)), 400
        if isinstance(error, InvalidPlayer):
            return jsonify(error=str(error)), 403
        if isinstance(error, (GameNotFoundError, PlayerNotFoundError)):
            return jsonify(error=str(error)), 404

        return jsonify(error=str(error)), 409

    @app.errorhandler(AuthFail)
    def auth_error(error):
        if request.endpoint == "auth.register":
            return jsonify(error=f"Registration failed: {error}"), 400

        response = jsonify(error="Unauthorized")
        response.status_code = 401

        if (
            request.endpoint == "auth.refresh"
            and cookie_auth()
            and request.cookies.get("refresh_token")
        ):
            set_tokens(response)

        return response

    @app.errorhandler(HTTPException)
    def http_error(error):
        response = error.get_response()
        message = error.description

        if isinstance(error, RequestEntityTooLarge):
            message = "Request body exceeds 16 KiB"
        elif response.status_code >= 500:
            message = "Internal server error"

        response.set_data(app.json.dumps({"error": message}))
        response.content_type = "application/json"
        return response
