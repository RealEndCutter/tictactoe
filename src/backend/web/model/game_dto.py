from dataclasses import dataclass


@dataclass
class CreateGameRequest:
    sign: int  # 1-X 2-O
    mode: str = "computer"


@dataclass
class GameMoveRequest:
    board: list[list[int]]


@dataclass
class GameResponse:
    id: str
    board: list[list[int]]
    player_x: str | None
    player_o: str | None
    result: str | None = None


@dataclass
class AvailableGameResponse:
    id: str
    creator_id: str
    creator_login: str
    available_sign: int


@dataclass
class GameListItemResponse:
    game_id: str
    x_player_login: str | None
    o_player_login: str | None
    state: str
