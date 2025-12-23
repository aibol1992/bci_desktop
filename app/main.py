import sys
from PySide6.QtWidgets import QApplication, QMainWindow, QStackedWidget

from app.config import CONFIG
from app.services.event_bus import EventBus
from app.services.cortex_client import CortexClient

from app.ui.role_selection import RoleSelectionScreen
from app.ui.cortex_monitor import CortexMonitorScreen
from app.ui.student_dashboard import StudentDashboard


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("BCI Cognitive Monitor")
        self.resize(1200, 760)

        # -------------------------
        # Thread-safe event bus
        # -------------------------
        self.bus = EventBus()
        self.bus.sig_event.connect(self.on_cortex_event)  # ALWAYS runs on UI thread

        # -------------------------
        # Screens
        # -------------------------
        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        self.role_screen = RoleSelectionScreen()
        self.monitor_screen = CortexMonitorScreen()
        self.student_dashboard = StudentDashboard(student_name="Student #5")

        self.stack.addWidget(self.role_screen)
        self.stack.addWidget(self.monitor_screen)
        self.stack.addWidget(self.student_dashboard)
        self.stack.setCurrentWidget(self.role_screen)

        # -------------------------
        # State
        # -------------------------
        self._role = None                 # "student" | "teacher"
        self._source = None               # "headset" | "dataset"
        self._active_headset_id = None
        self._active_session_id = None

        # -------------------------
        # Cortex client
        # IMPORTANT: on_event posts to bus (thread-safe)
        # -------------------------
        self.cortex = CortexClient(
            url=CONFIG.cortex_url,
            client_id=CONFIG.client_id,
            client_secret=CONFIG.client_secret,
            license_key=CONFIG.license_key,
            on_event=lambda t, p: self.bus.post(t, p),  # ✅ safe
        )

        # -------------------------
        # UI wiring
        # -------------------------
        self.role_screen.proceed.connect(self.on_proceed)
        self.monitor_screen.btn_connect.clicked.connect(self.on_connect_clicked)
        self.monitor_screen.btn_query.clicked.connect(self.on_query_headsets_clicked)

    # -------------------------
    # UI handlers
    # -------------------------
    def on_proceed(self, payload: dict):
        self._source = payload.get("source")
        self._role = payload.get("role")

        self.stack.setCurrentWidget(self.monitor_screen)

        self.monitor_screen.append(f"Selected source: {self._source}, role: {self._role}")
        self.monitor_screen.append(f"Cortex URL: {CONFIG.cortex_url}")
        self.monitor_screen.append("Click 'Connect to Cortex' to start.")
        self.monitor_screen.append(f"CLIENT_ID present: {bool(CONFIG.client_id)}")
        self.monitor_screen.append(f"CLIENT_SECRET present: {bool(CONFIG.client_secret)}")

    def on_connect_clicked(self):
        self.monitor_screen.append("[UI] Connect button pressed.")
        try:
            self.cortex.connect()
        except Exception as e:
            self.monitor_screen.append(f"[UI-ERROR] connect() failed: {e}")

    def on_query_headsets_clicked(self):
        try:
            self.cortex.query_headsets()
        except Exception as e:
            self.monitor_screen.append(f"[UI-ERROR] query_headsets() failed: {e}")

    # -------------------------
    # Cortex events (UI thread)
    # -------------------------
    def on_cortex_event(self, event_type: str, data):
        # ---- status/log ----
        if event_type == "status":
            ok = bool(data.get("connected"))
            self.monitor_screen.set_cortex_connected(ok)
            self.monitor_screen.append(f"[STATUS] connected={ok}")
            self.student_dashboard.set_connected(ok)
            return

        if event_type == "log":
            self.monitor_screen.append((data or {}).get("text", "") if isinstance(data, dict) else str(data))
            return

        if event_type == "rpc_ok":
            self.monitor_screen.append(f"[RPC] id={data.get('id')} result received")
            return

        if event_type == "rpc_error":
            self.monitor_screen.append(f"[RPC-ERROR] {data}")
            return

        if event_type == "error":
            # data: {"error": "..."}
            if isinstance(data, dict):
                self.monitor_screen.append(f"[ERROR] {data.get('error')}")
            else:
                self.monitor_screen.append(f"[ERROR] {data}")
            return

        if event_type == "access":
            self.monitor_screen.append(f"[access] {data}")
            return

        # ---- pipeline ----
        if event_type == "token":
            self.monitor_screen.append("[PIPELINE] Token OK → querying headsets...")
            try:
                self.cortex.query_headsets()
            except Exception as e:
                self.monitor_screen.append(f"[PIPELINE-ERROR] query_headsets failed: {e}")
            return

        if event_type == "headsets":
            items = data.get("items", []) if isinstance(data, dict) else []
            if not items:
                self.monitor_screen.append("[HEADSETS] None found. Check Emotiv Launcher connection.")
                self.monitor_screen.set_headset_status("❌ Not found")
                return

            hs = items[0]
            headset_id = hs.get("id") or hs.get("headsetId") or hs.get("uuid") or hs.get("serialNumber")
            self._active_headset_id = headset_id

            self.monitor_screen.append(f"[HEADSETS] Found first headset: {hs}")
            self.monitor_screen.set_headset_status("✅ Found")
            self.monitor_screen.append(f"[PIPELINE] Creating session for headset={headset_id} ...")

            try:
                self.cortex.create_session(headset_id)
            except Exception as e:
                self.monitor_screen.append(f"[PIPELINE-ERROR] create_session failed: {e}")
            return

        if event_type == "session":
            if isinstance(data, dict):
                sid = data.get("id")
                status = data.get("status")
            else:
                sid, status = None, None

            self._active_session_id = sid
            self.monitor_screen.append(f"[SESSION] id={sid}, status={status} ✅")
            self.monitor_screen.append("[PIPELINE] Subscribing to MET (real-time metrics)...")

            try:
                self.cortex.subscribe(sid, ["met"])
            except Exception as e:
                self.monitor_screen.append(f"[PIPELINE-ERROR] subscribe failed: {e}")
            return

        if event_type == "subscribed":
            self.monitor_screen.append(f"[SUBSCRIBED] {data}")
            self.monitor_screen.append("[INFO] Waiting for MET stream packets...")
            if self._role == "student":
                self.stack.setCurrentWidget(self.student_dashboard)
            return

        # ---- stream ----
        if event_type == "met":
            try:
                self.student_dashboard.update_from_met(data)
            except Exception as e:
                self.monitor_screen.append(f"[UI-ERROR] dashboard update failed: {e}")
            return

        # fallback
        self.monitor_screen.append(f"[{event_type}] {data}")


def main():
    app = QApplication(sys.argv)
    w = MainWindow()
    w.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
