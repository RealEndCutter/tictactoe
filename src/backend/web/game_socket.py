from contextlib import contextmanager, suppress
from dataclasses import asdict, dataclass, field
from socket import SHUT_WR
from threading import Event, Lock
from time import time
from uuid import UUID

from flask import Flask, g, request
from flask_sock import Sock

from backend.domain.service.auth_exceptions import AuthFail
from backend.domain.service.auth_service import AuthService
from backend.domain.service.exceptions import GameNotFoundError, InvalidPlayer
from backend.domain.service.game_service import GameService
from backend.web.mapper.game_mapper import game_to_response


class ConnectionLimitReached(Exception):
    pass


@dataclass(eq=False)
class Subscription:
    user_id: UUID
    session_id: UUID
    changed: Event = field(default_factory=Event)

    def wait_for_change(self, ws, expires_at):
        while not self.changed.wait(timeout=1):
            if time() >= expires_at:
                raise AuthFail("Access token expired")

            if ws.receive(timeout=0) is not None:
                close_socket(ws, 1008)
                return False

        return True


def close_socket(ws, code):
    with suppress(OSError):
        ws.close(code)


def register_game_socket(app: Flask, games: GameService, auth: AuthService):
    app.config["SOCK_SERVER_OPTIONS"] = {"ping_interval": 25, "max_message_size": 1024}
    sock = Sock(app)
    rooms: dict[UUID, set[Subscription]] = {}
    connections: dict[UUID, int] = {}
    limit = app.config["WS_MAX_CONNECTIONS_PER_USER"]
    lock = Lock()

    @contextmanager
    def subscribe(game_id, subscription):
        user_id = subscription.user_id

        with lock:
            count = connections.get(user_id, 0)
            if count >= limit:
                raise ConnectionLimitReached()

            connections[user_id] = count + 1
            rooms.setdefault(game_id, set()).add(subscription)

        try:
            yield
        finally:
            with lock:
                rooms[game_id].remove(subscription)
                if not rooms[game_id]:
                    del rooms[game_id]

                connections[user_id] -= 1
                if not connections[user_id]:
                    del connections[user_id]

    @app.after_request
    def notify_players(response):
        if not 200 <= response.status_code < 300 or request.method not in ("POST", "DELETE"):
            return response

        game_id = (request.view_args or {}).get("game_id")

        with lock:
            if request.blueprint == "game" and game_id:
                for sub in rooms.get(game_id, ()):
                    sub.changed.set()
            elif request.endpoint in ("game.delete_waiting_games", "auth.logout"):
                logout = request.endpoint == "auth.logout"

                for room in rooms.values():
                    for sub in room:
                        matches = (
                            sub.session_id == g.auth_session_id
                            if logout
                            else sub.user_id == g.user_id
                        )
                        if matches:
                            sub.changed.set()

        return response

    @sock.route("/ws/game/<uuid:game_id>")
    def watch_game(ws, game_id):
        try:
            scheme = "https" if request.is_secure else "http"
            if request.headers.get("Origin") != f"{scheme}://{request.host}":
                return close_socket(ws, 4403)

            token = request.cookies.get("access_token")
            if not token:
                return close_socket(ws, 4401)

            claims = auth.auth_token(token)
            sub = Subscription(claims.user_id, claims.session_id)

            with subscribe(game_id, sub):
                while True:
                    sub.changed.clear()
                    game = games.get_game(game_id, claims.user_id)
                    auth.auth_token(token)
                    ws.send(app.json.dumps(asdict(game_to_response(game))))

                    if game.is_finished():
                        return close_socket(ws, 1000)

                    if not sub.wait_for_change(ws, claims.expires_at):
                        return

        except ConnectionLimitReached:
            close_socket(ws, 4429)
        except AuthFail:
            close_socket(ws, 4401)
        except InvalidPlayer:
            close_socket(ws, 4403)
        except GameNotFoundError:
            close_socket(ws, 4404)
        except OSError:
            return
        finally:
            if "werkzeug.socket" in request.environ:
                ws.thread.join(timeout=0.25)
                with suppress(OSError):
                    request.environ["werkzeug.socket"].shutdown(SHUT_WR)
