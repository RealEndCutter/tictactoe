class GameError(Exception):
    default_message = "Game error"

    def __init__(self, message: str | None = None):
        super().__init__(message or self.default_message)


class InvalidBoardError(GameError):
    default_message = "Invalid board"


class InvalidPlayer(GameError):
    default_message = "Invalid player"


class PlayerNotFoundError(GameError):
    default_message = "Player not found"


class GameNotFoundError(GameError):
    default_message = "Game not found"


class NotYourTurnError(GameError):
    default_message = "Not your turn"
