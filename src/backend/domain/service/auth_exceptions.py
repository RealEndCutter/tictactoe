class AuthFail(Exception):
    default_message = "Authentication failed"

    def __init__(self, message: str | None = None):
        super().__init__(message or self.default_message)


class InvalidLogin(AuthFail):
    default_message = "Invalid login"


class LoginAlreadyExists(AuthFail):
    default_message = "Login already exists"


class BadLogin(AuthFail):
    default_message = "Login has restricted symbols"


class InvalidPassword(AuthFail):
    default_message = "Invalid password"


class BadPassword(AuthFail):
    default_message = "Password is weak"
