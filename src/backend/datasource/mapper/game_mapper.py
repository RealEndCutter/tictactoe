from backend.datasource.mapper.user_mapper import to_domain as user_to_domain
from backend.datasource.model.game_entity import GameEntity
from backend.domain.model.game import Game
from backend.domain.model.game_board import GameBoard


def to_entity(game: Game) -> GameEntity:

    return GameEntity(
        id=game.id,
        board=game.board.field,
        player_x_id=game.player_x.id if game.player_x else None,
        player_o_id=game.player_o.id if game.player_o else None,
        state=game.state,
        created_at=game.created_at,
    )


def to_domain(entity: GameEntity) -> Game:
    game_board = GameBoard(field=entity.board)
    game = Game(
        id=entity.id,
        board=game_board,
        player_x=user_to_domain(entity.player_x) if entity.player_x else None,
        player_o=user_to_domain(entity.player_o) if entity.player_o else None,
    )

    game.state = entity.state
    game.created_at = entity.created_at

    return game
