import uuid

COMPUTER_ID = uuid.UUID(int=0)
COMPUTER_LOGIN = "computer"


class User:
    def __init__(self, login: str, password: str, id=None):
        self.id = uuid.uuid4() if id is None else id
        self.login = login
        self.password = password
