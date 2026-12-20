from flask import Blueprint, g, jsonify
from werkzeug.exceptions import NotFound

from backend.domain.service.user_service import UserService


def create_user_blueprint(service: UserService, require_auth) -> Blueprint:
    bp = Blueprint("user", __name__)

    def user_response(user_id):
        user = service.get_by_id(user_id)
        if user is None:
            raise NotFound("User not found")

        return jsonify(id=str(user.id), login=user.login)

    @bp.get("/user/me")
    @require_auth
    def get_current_user():
        return user_response(g.user_id)

    @bp.get("/user/<uuid:user_id>")
    @require_auth
    def get_user(user_id):
        return user_response(user_id)

    return bp
