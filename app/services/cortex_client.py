import json
import ssl
import threading
from dataclasses import dataclass
from typing import Any, Callable, Optional

import websocket


@dataclass
class CortexState:
    connected: bool = False
    cortex_token: Optional[str] = None
    last_error: Optional[str] = None


class CortexClient:
    def __init__(
        self,
        url: str,
        client_id: str,
        client_secret: str,
        license_key: str,
        on_event: Callable[[str, Any], None],
    ):
        self.url = url
        self.client_id = client_id
        self.client_secret = client_secret
        self.license_key = license_key
        self.on_event = on_event

        self.state = CortexState()

        self._ws: Optional[websocket.WebSocketApp] = None
        self._thread: Optional[threading.Thread] = None
        self._id = 0
        self._lock = threading.Lock()

    def _next_id(self) -> int:
        with self._lock:
            self._id += 1
            return self._id

    def send(self, payload: dict) -> None:
        if not self._ws:
            raise RuntimeError("WebSocket not connected")
        self._ws.send(json.dumps(payload))

    # ------------------- public -------------------
    def connect(self) -> None:
        if self._ws is not None:
            return  # already connected/connecting

        def _on_open(ws):
            self.state.connected = True
            self.state.last_error = None
            self.on_event("status", {"connected": True})

            if not (self.client_id and self.client_secret):
                self.on_event("log", {"text": "[WARN] Missing CLIENT_ID/CLIENT_SECRET in .env"})
                return

            self.on_event("log", {"text": "[ACCESS] requesting approval in Emotiv Launcher..."})
            self.request_access()

        def _on_message(ws, message: str):
            try:
                data = json.loads(message)
            except Exception:
                self.on_event("raw", message)
                return

            # RPC error
            if isinstance(data, dict) and "error" in data:
                self.on_event("rpc_error", data["error"])
                return

            # Stream packets
            if isinstance(data, dict):
                if "met" in data:
                    self.on_event("met", data["met"])
                if "eeg" in data:
                    self.on_event("eeg", data["eeg"])
                if "pow" in data:
                    self.on_event("pow", data["pow"])

            # RPC result
            if isinstance(data, dict) and "result" in data:
                result = data["result"]

                # requestAccess
                if isinstance(result, dict) and "accessGranted" in result:
                    granted = bool(result.get("accessGranted"))
                    self.on_event("access", {"granted": granted})
                    if granted:
                        self.on_event("log", {"text": "[ACCESS] granted ✅"})
                        self.authorize()
                    else:
                        self.on_event("log", {"text": "[ACCESS] NOT granted ❌ (check Launcher approvals/account)"})

                # authorize -> cortexToken
                if isinstance(result, dict) and "cortexToken" in result:
                    self.state.cortex_token = result["cortexToken"]
                    self.on_event("token", {"cortexToken": self.state.cortex_token})
                    self.on_event("log", {"text": "[AUTH] cortexToken received ✅"})

                # queryHeadsets -> list
                if isinstance(result, list):
                    self.on_event("headsets", {"items": result})

                # createSession -> dict with id/status
                if isinstance(result, dict) and ("id" in result) and ("status" in result):
                    self.on_event("session", {"id": result.get("id"), "status": result.get("status")})

                # subscribe -> dict with success
                if isinstance(result, dict) and ("success" in result):
                    self.on_event("subscribed", result)

                # generic ok marker
                if "id" in data:
                    self.on_event("rpc_ok", {"id": data.get("id")})

        def _on_error(ws, error):
            self.state.last_error = str(error)
            self.on_event("error", {"error": self.state.last_error})

        def _on_close(ws, close_status_code, close_msg):
            self.state.connected = False
            self.on_event("status", {"connected": False, "code": close_status_code, "msg": close_msg})
            # allow reconnect
            self._ws = None
            self._thread = None

        self._ws = websocket.WebSocketApp(
            self.url,
            on_open=_on_open,
            on_message=_on_message,
            on_error=_on_error,
            on_close=_on_close,
        )

        sslopt = {"cert_reqs": ssl.CERT_NONE, "check_hostname": False}

        self._thread = threading.Thread(
            target=lambda: self._ws.run_forever(sslopt=sslopt, ping_interval=10, ping_timeout=5),
            daemon=True,
        )
        self._thread.start()

    def close(self) -> None:
        if self._ws:
            try:
                self._ws.close()
            except Exception:
                pass
        self._ws = None
        self._thread = None
        self.state.connected = False

    # ------------------- Cortex RPC -------------------
    def request_access(self) -> None:
        msg = {
            "jsonrpc": "2.0",
            "method": "requestAccess",
            "params": {"clientId": self.client_id, "clientSecret": self.client_secret},
            "id": self._next_id(),
        }
        self.send(msg)

    def authorize(self) -> None:
        params = {
            "clientId": self.client_id,
            "clientSecret": self.client_secret,
            "debit": 1,
        }
        # license: send only if non-empty
        if self.license_key and self.license_key.strip():
            params["license"] = self.license_key.strip()

        msg = {
            "jsonrpc": "2.0",
            "method": "authorize",
            "params": params,
            "id": self._next_id(),
        }
        self.send(msg)

    def query_headsets(self) -> None:
        msg = {
            "jsonrpc": "2.0",
            "method": "queryHeadsets",
            "params": {},
            "id": self._next_id(),
        }
        self.send(msg)

    def create_session(self, headset_id: str) -> None:
        if not self.state.cortex_token:
            raise RuntimeError("No cortexToken. Authorize first.")
        msg = {
            "jsonrpc": "2.0",
            "method": "createSession",
            "params": {
                "cortexToken": self.state.cortex_token,
                "headset": headset_id,
                "status": "active",
            },
            "id": self._next_id(),
        }
        self.send(msg)

    def subscribe(self, session_id: str, streams: list[str]) -> None:
        if not self.state.cortex_token:
            raise RuntimeError("No cortexToken. Authorize first.")
        msg = {
            "jsonrpc": "2.0",
            "method": "subscribe",
            "params": {
                "cortexToken": self.state.cortex_token,
                "session": session_id,
                "streams": streams,
            },
            "id": self._next_id(),
        }
        self.send(msg)

    def close_session(self, session_id: str) -> None:
        if not self.state.cortex_token:
            raise RuntimeError("No cortexToken. Authorize first.")
        if not session_id:
            raise RuntimeError("No active session id.")
        msg = {
            "jsonrpc": "2.0",
            "method": "updateSession",
            "params": {
                "cortexToken": self.state.cortex_token,
                "session": session_id,
                "status": "close",
            },
            "id": self._next_id(),
        }
        self.send(msg)
