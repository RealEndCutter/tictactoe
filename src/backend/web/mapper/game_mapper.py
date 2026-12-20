from copy import deepcopy

from backend.domain.model.game import Game
from backend.domain.model.game_board import Cell, GameBoard
from backend.web.model.game_dto import (
    AvailableGameResponse,
    CreateGameRequest,
    GameListItemResponse,
    GameMoveRequest,
    GameResponse,
)


def game_to_response(game: Game) -> GameResponse:
    return GameResponse(
        id=str(game.id),
        board=deepcopy(game.board.field),
        player_x=str(game.player_x.id) if game.player_x else None,
        player_o=str(game.player_o.id) if game.player_o else None,
        result=game.state,
    )


def board_from_request(req: GameMoveRequest) -> GameBoard:
    return GameBoard(field=req.board)


def sign_from_request(req: CreateGameRequest) -> Cell:
    return Cell(req.sign)


def game_to_available_response(game: Game) -> AvailableGameResponse:
    if game.player_x is not None and game.player_o is None:
        creator = game.player_x
        available_sign = Cell.O
    elif game.player_o is not None and game.player_x is None:
        creator = game.player_o
        available_sign = Cell.X
    else:
        raise ValueError("Available game must have exactly one player")

    return AvailableGameResponse(
        id=str(game.id),
        creator_id=str(creator.id),
        creator_login=creator.login,
        available_sign=available_sign.value,
    )


def game_to_list_item_response(game: Game) -> GameListItemResponse:
    return GameListItemResponse(
        game_id=str(game.id),
        x_player_login=game.player_x.login if game.player_x is not None else None,
        o_player_login=game.player_o.login if game.player_o is not None else None,
        state=game.state,
    )
