import json
import logging
import sys
from dataclasses import asdict, dataclass
from typing import Any, Callable, Self, TypedDict
from uuid import UUID, uuid4

import websocket

logger = logging.getLogger(__name__)


@dataclass
class Host:
    port: int
    token: str
    connect_token: str
    extension_id: str

    class InputStream(TypedDict):
        nlPort: str
        nlToken: str
        nlConnectToken: str
        nlExtensionId: str

    @classmethod
    def from_stdin(cls) -> Self:
        data: "Host.InputStream" = json.loads(sys.stdin.read())
        return cls(
            port=int(data["nlPort"]),
            token=data["nlToken"],
            connect_token=data["nlConnectToken"],
            extension_id=data["nlExtensionId"],
        )

    @property
    def url(self) -> str:
        return f"ws://localhost:{self.port}?extensionId={self.extension_id}&connectToken={self.connect_token}"


@dataclass
class Event:
    event: str
    data: dict[str, Any] | str | None


@dataclass
class Message:
    id: UUID
    method: str
    access_token: str
    data: Event

    def dumps(self) -> str:
        return json.dumps(
            {
                "id": str(self.id),
                "method": self.method,
                "accessToken": self.access_token,
                "data": asdict(self.data),
            }
        )


class NeutralinojsExtension:
    _handlers: dict[str, Callable[[Self, Any], None]]
    _logger: logging.Logger
    _host: Host | None
    _ws: websocket.WebSocketApp | None

    def __init__(self):
        self._handlers = {}
        self._logger = logger.getChild(self.__class__.__name__)
        self._host = None
        self._ws = None

    @property
    def logger(self) -> logging.Logger:
        return self._logger

    def _on_open(self, ws: websocket.WebSocketApp) -> None:
        self._logger.info("Connection opened")

    def _on_close(self, ws: websocket.WebSocketApp, code: int, reason: str) -> None:
        self._logger.info(f"Connection closed with code {code} and reason {reason}")

    def _on_error(self, ws: websocket.WebSocketApp, error: Exception) -> None:
        self._logger.warning(f"Error: {error}")

    def _on_message(self, ws: websocket.WebSocketApp, message: str | bytes) -> None:
        self._logger.debug(message)
        msg = json.loads(message)
        if "event" not in msg:
            # self._logger.warning(f"Invalid message received: {msg}")
            return
        if msg["event"] not in self._handlers:
            self._logger.info(f"Unknown event received: {msg['event']}")
            return
        self._handlers[msg["event"]](self, msg.get("data", None))  # type: ignore[invaiid-argument-type]

    def event(self, name: str) -> Callable[[Callable[[Self, Any], None]], None]:
        if name in self._handlers:
            self._logger.warning(f"Event '{name}' is already registered")

        def _event(func: Callable[[Self, Any], None]):
            self._logger.debug("Register event '%s' for %s", name, func)
            self._handlers[name] = func  # type: ignore[invalid-assignment]

        return _event

    def send(self, method: str, event: Event) -> None:
        if self._host is None or self._ws is None:
            self._logger.warning("Host is not initialized")
            return
        self._logger.debug(f"Sending data '{method}' with data {event}")
        message = Message(
            id=uuid4(), method=method, data=event, access_token=self._host.token
        )
        self._ws.send(message.dumps())

    def start(self, host: Host):
        self._host = host
        self._ws = websocket.WebSocketApp(
            host.url,
            on_open=self._on_open,
            on_close=self._on_close,
            on_error=self._on_error,
            on_message=self._on_message,
        )
        self._ws.run_forever()
