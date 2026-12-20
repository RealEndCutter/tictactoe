from dataclasses import asdict

from flask import Blueprint, g, jsonify, request
from werkzeug.exceptions import BadRequest

from backend.domain.model.game_board import Cell
from backend.domain.service.game_service import GameService
from backend.web.mapper.game_mapper import (
    board_from_request,
    game_to_available_response,
    game_to_list_item_response,
    game_to_response,
    sign_from_request,
)
from backend.web.model.game_dto import CreateGameRequest, GameMoveRequest


def read_json_object() -> dict:
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise BadRequest("Expected JSON object")

    return data


def create_game_blueprint(service: GameService, require_auth) -> Blueprint:
    bp = Blueprint("game", __name__)

    @bp.delete("/game/waiting")
    @require_auth
    def delete_waiting_games():
        service.delete_waiting_games(g.user_id)
        return "", 204

    @bp.delete("/game/<uuid:game_id>")
    @require_auth
    def delete_game_by_id(game_id):
        service.delete_game_by_id(game_id, g.user_id)
        return "", 204

    @bp.post("/game/<uuid:game_id>/resign")
    @require_auth
    def resign_game(game_id):
        game = service.resign_game(game_id, g.user_id)
        return jsonify(asdict(game_to_response(game)))

    @bp.get("/game/active")
    @require_auth
    def get_active_games():
        games = service.get_active_games(g.user_id)
        return jsonify([asdict(game_to_list_item_response(game)) for game in games])

    @bp.get("/game/finished")
    @require_auth
    def get_finished_games():
        games = service.get_finished_games(g.user_id)
        return jsonify([asdict(game_to_list_item_response(game)) for game in games])

    @bp.get("/game/leaderboard")
    @require_auth
    def get_leaderboard():
        limit = request.args.get("n", type=int)
        if limit is None or not 1 <= limit <= 2**63 - 1:
            raise BadRequest("n must be a positive 64-bit integer")

        return jsonify([asdict(entry) for entry in service.get_leaderboard(limit)])

    @bp.get("/game/<uuid:game_id>")
    @require_auth
    def get_game(game_id):
        game = service.get_game(game_id, g.user_id)
        return jsonify(asdict(game_to_response(game)))

    @bp.post("/game/<uuid:game_id>/join")
    @require_auth
    def join_game(game_id):
        game = service.join_game(game_id, g.user_id)
        return jsonify(asdict(game_to_response(game)))

    @bp.get("/game/available")
    @require_auth
    def get_available_games():
        games = service.get_available_games(g.user_id)
        return jsonify([asdict(game_to_available_response(game)) for game in games])

    @bp.post("/game")
    @require_auth
    def create_game():
        data = read_json_object()
        sign = data.get("sign")
        mode = data.get("mode", "computer")

        if type(sign) is not int or sign not in (Cell.X, Cell.O):
            raise BadRequest("Cannot create game. Sign must be 1 (X) or 2 (O)")

        if mode not in ("human", "computer"):
            raise BadRequest("Mode must be human or computer")

        req = CreateGameRequest(sign=sign, mode=mode)
        game = service.create_game(g.user_id, sign_from_request(req), req.mode)
        return jsonify(asdict(game_to_response(game))), 201

    @bp.post("/game/<uuid:game_id>")
    @require_auth
    def make_move(game_id):
        data = read_json_object()
        if not isinstance(data.get("board"), list):
            raise BadRequest("There is no board in request")

        req = GameMoveRequest(board=data["board"])
        game = service.make_move(game_id, g.user_id, board_from_request(req))
        return jsonify(asdict(game_to_response(game)))

    return bp
