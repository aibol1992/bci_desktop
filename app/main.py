import sys
from PySide6.QtWidgets import QApplication, QMainWindow, QStackedWidget

from app.config import CONFIG
from app.i18n.i18n import I18n
from app.services.event_bus import EventBus
from app.services.cortex_client import CortexClient

from app.ui.role_selection import RoleSelectionScreen
from app.ui.cortex_monitor import CortexMonitorScreen
from app.ui.student_dashboard import StudentDashboard
from app.ui.teacher_dashboard import TeacherDashboard


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.i18n = I18n(CONFIG.lang)
        self.setWindowTitle(self.i18n.tr("app.title"))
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

        self.role_screen = RoleSelectionScreen(self.i18n)
        self.monitor_screen = CortexMonitorScreen(self.i18n)
        self.student_dashboard = StudentDashboard(self.i18n, student_name="Student #5")
        self.teacher_dashboard = TeacherDashboard(self.i18n)

        self.stack.addWidget(self.role_screen)
        self.stack.addWidget(self.monitor_screen)
        self.stack.addWidget(self.student_dashboard)
        self.stack.addWidget(self.teacher_dashboard)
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
        self.i18n.language_changed.connect(self._apply_texts)
        self._apply_texts()

    # -------------------------
    # UI handlers
    # -------------------------
    def on_proceed(self, payload: dict):
        self._source = payload.get("source")
        self._role = payload.get("role")

        self.stack.setCurrentWidget(self.monitor_screen)

        self.monitor_screen.append(
            self.i18n.tr(
                "monitor.log.selected_source",
                source=self._source_label(self._source),
                role=self._role_label(self._role),
            )
        )
        self.monitor_screen.append(self.i18n.tr("monitor.log.cortex_url", url=CONFIG.cortex_url))
        self.monitor_screen.append(
            self.i18n.tr("monitor.log.click_connect", btn=self.i18n.tr("monitor.btn.connect"))
        )
        self.monitor_screen.append(
            self.i18n.tr("monitor.log.client_id", present=self._bool_text(bool(CONFIG.client_id)))
        )
        self.monitor_screen.append(
            self.i18n.tr("monitor.log.client_secret", present=self._bool_text(bool(CONFIG.client_secret)))
        )

    def on_connect_clicked(self):
        self.monitor_screen.append(self.i18n.tr("monitor.log.connect_pressed"))
        try:
            self.cortex.connect()
        except Exception as e:
            self.monitor_screen.append(self.i18n.tr("monitor.log.connect_failed", error=e))

    def on_query_headsets_clicked(self):
        try:
            self.cortex.query_headsets()
        except Exception as e:
            self.monitor_screen.append(self.i18n.tr("monitor.log.query_failed", error=e))

    # -------------------------
    # Cortex events (UI thread)
    # -------------------------
    def on_cortex_event(self, event_type: str, data):
        # ---- status/log ----
        if event_type == "status":
            ok = bool(data.get("connected"))
            self.monitor_screen.set_cortex_connected(ok)
            self.monitor_screen.append(self.i18n.tr("monitor.log.status", ok=ok))
            self.student_dashboard.set_connected(ok)
            self.teacher_dashboard.set_connected(ok)
            return

        if event_type == "log":
            self.monitor_screen.append((data or {}).get("text", "") if isinstance(data, dict) else str(data))
            return

        if event_type == "rpc_ok":
            self.monitor_screen.append(self.i18n.tr("monitor.log.rpc_ok", id=data.get("id")))
            return

        if event_type == "rpc_error":
            self.monitor_screen.append(self.i18n.tr("monitor.log.rpc_error", error=data))
            return

        if event_type == "error":
            # data: {"error": "..."}
            if isinstance(data, dict):
                self.monitor_screen.append(self.i18n.tr("monitor.log.error", error=data.get("error")))
            else:
                self.monitor_screen.append(self.i18n.tr("monitor.log.error", error=data))
            return

        if event_type == "access":
            self.monitor_screen.append(self.i18n.tr("monitor.log.access", data=data))
            return

        # ---- pipeline ----
        if event_type == "token":
            self.monitor_screen.append(self.i18n.tr("monitor.log.token"))
            try:
                self.cortex.query_headsets()
            except Exception as e:
                self.monitor_screen.append(self.i18n.tr("monitor.log.query_failed", error=e))
            return

        if event_type == "headsets":
            items = data.get("items", []) if isinstance(data, dict) else []
            if not items:
                self.monitor_screen.append(self.i18n.tr("monitor.log.headsets_none"))
                self.monitor_screen.set_headset_status("monitor.headset.not_found")
                return

            hs = items[0]
            headset_id = hs.get("id") or hs.get("headsetId") or hs.get("uuid") or hs.get("serialNumber")
            self._active_headset_id = headset_id

            self.monitor_screen.append(self.i18n.tr("monitor.log.headsets_found", headset=hs))
            self.monitor_screen.set_headset_status("monitor.headset.found")
            self.monitor_screen.append(
                self.i18n.tr("monitor.log.pipeline_create", headset_id=headset_id)
            )

            try:
                self.cortex.create_session(headset_id)
            except Exception as e:
                self.monitor_screen.append(
                    self.i18n.tr("monitor.log.pipeline_create_failed", error=e)
                )
            return

        if event_type == "session":
            if isinstance(data, dict):
                sid = data.get("id")
                status = data.get("status")
            else:
                sid, status = None, None

            self._active_session_id = sid
            self.monitor_screen.append(self.i18n.tr("monitor.log.session", id=sid, status=status))
            self.monitor_screen.append(self.i18n.tr("monitor.log.pipeline_subscribe"))

            try:
                self.cortex.subscribe(sid, ["met"])
            except Exception as e:
                self.monitor_screen.append(self.i18n.tr("monitor.log.subscribe_failed", error=e))
            return

        if event_type == "subscribed":
            self.monitor_screen.append(self.i18n.tr("monitor.log.subscribed", data=data))
            self.monitor_screen.append(self.i18n.tr("monitor.log.waiting_met"))
            if self._role == "student":
                self.stack.setCurrentWidget(self.student_dashboard)
            if self._role == "teacher":
                self.stack.setCurrentWidget(self.teacher_dashboard)
            return

        # ---- stream ----
        if event_type == "met":
            try:
                if self._role == "student":
                    self.student_dashboard.update_from_met(data)
                if self._role == "teacher":
                    self.teacher_dashboard.update_from_met(data)
            except Exception as e:
                self.monitor_screen.append(
                    self.i18n.tr("monitor.log.dashboard_update_failed", error=e)
                )
            return

        # fallback
        self.monitor_screen.append(self.i18n.tr("monitor.log.fallback", event=event_type, data=data))

    def _apply_texts(self):
        self.setWindowTitle(self.i18n.tr("app.title"))

    def _role_label(self, role: str | None) -> str:
        if role == "teacher":
            return self.i18n.tr("role.teacher")
        if role == "student":
            return self.i18n.tr("role.student")
        return str(role) if role else ""

    def _source_label(self, source: str | None) -> str:
        if source == "headset":
            return self.i18n.tr("source.headset")
        if source == "dataset":
            return self.i18n.tr("source.dataset")
        return str(source) if source else ""

    def _bool_text(self, value: bool) -> str:
        return self.i18n.tr("bool.yes") if value else self.i18n.tr("bool.no")


def main():
    app = QApplication(sys.argv)
    w = MainWindow()
    w.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
