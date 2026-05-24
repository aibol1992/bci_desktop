import sys
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QApplication, QMainWindow, QStackedWidget
from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)
from PySide6.QtMultimedia import QMediaDevices
from PySide6.QtMultimediaWidgets import QVideoWidget

from app.config import CONFIG
from app.i18n.i18n import I18n
from app.services.event_bus import EventBus
from app.services.cortex_client import CortexClient
from app.services.session_recorder import SessionRecorder

from app.ui.role_selection import RoleSelectionScreen
from app.ui.cortex_monitor import CortexMonitorScreen
from app.ui.student_dashboard import StudentDashboard
from app.ui.teacher_dashboard import TeacherDashboard


class RecordingPanel(QFrame):
    stop_requested = Signal()
    resume_requested = Signal()

    def __init__(self, i18n: I18n, parent: QWidget | None = None):
        super().__init__(parent)
        self.i18n = i18n
        self._state = "waiting"
        self._saved_path = ""
        self.setObjectName("recordingPanel")
        self.setFixedSize(310, 345)
        self.setAttribute(Qt.WA_StyledBackground, True)

        root = QVBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(8)

        header = QHBoxLayout()
        header.setSpacing(8)

        self.dot = QLabel()
        self.dot.setFixedSize(10, 10)
        self.dot.setObjectName("recordingDot")
        header.addWidget(self.dot)

        self.title = QLabel()
        self.title.setObjectName("recordingTitle")
        header.addWidget(self.title)
        header.addStretch(1)

        root.addLayout(header)

        self.video_widget = QVideoWidget(self)
        self.video_widget.setMinimumHeight(160)
        self.video_widget.setObjectName("recordingVideo")
        root.addWidget(self.video_widget, 1)

        self.metrics = QLabel()
        self.metrics.setObjectName("recordingMetrics")
        self.metrics.setWordWrap(True)
        root.addWidget(self.metrics)

        self.btn_stop = QPushButton()
        self.btn_stop.setObjectName("stopSessionBtn")
        self.btn_stop.clicked.connect(self.stop_requested.emit)
        root.addWidget(self.btn_stop)

        action_row = QHBoxLayout()
        action_row.setSpacing(8)

        self.btn_resume = QPushButton()
        self.btn_resume.setObjectName("resumeSessionBtn")
        self.btn_resume.clicked.connect(self.resume_requested.emit)
        action_row.addWidget(self.btn_resume)

        root.addLayout(action_row)

        self.setStyleSheet("""
            QFrame#recordingPanel {
                background: rgba(15, 17, 22, 235);
                border: 1px solid rgba(255, 255, 255, 0.16);
                border-radius: 12px;
            }
            QLabel#recordingDot {
                background: #EF4444;
                border-radius: 5px;
            }
            QLabel#recordingTitle {
                color: white;
                font-weight: 800;
                font-size: 12px;
            }
            QVideoWidget#recordingVideo {
                background: #05070A;
                border-radius: 8px;
            }
            QLabel#recordingMetrics {
                color: rgba(255, 255, 255, 0.88);
                font-size: 11px;
                font-weight: 600;
            }
            QPushButton#stopSessionBtn {
                background: #DC2626;
                color: white;
                border: none;
                border-radius: 9px;
                padding: 8px 10px;
                font-weight: 800;
                font-size: 12px;
            }
            QPushButton#stopSessionBtn:hover {
                background: #B91C1C;
            }
            QPushButton#resumeSessionBtn {
                background: #2563EB;
                color: white;
                border: none;
                border-radius: 9px;
                padding: 8px 10px;
                font-weight: 800;
                font-size: 12px;
            }
            QPushButton:disabled {
                background: rgba(255,255,255,0.08);
                color: rgba(255,255,255,0.40);
                border: none;
            }
        """)
        self.i18n.language_changed.connect(self._apply_texts)
        self._apply_texts()
        self.set_recording(False)
        self.hide()

    def set_metrics(self, metrics: dict):
        self.metrics.setText(
            self.i18n.tr(
                "recording.metrics_writing",
                attention=metrics.get("attention", 0),
                workload=metrics.get("workload", 0),
                drowsiness=metrics.get("drowsiness", 0),
            )
        )

    def set_recording(self, recording: bool):
        self.btn_stop.setEnabled(recording)
        self.btn_resume.setEnabled(not recording)
        self.dot.setStyleSheet(
            "background: #EF4444; border-radius: 5px;"
            if recording
            else "background: #9CA3AF; border-radius: 5px;"
        )

    def set_waiting(self):
        self._state = "waiting"
        self.title.setText(self.i18n.tr("recording.title.active"))
        self.metrics.setText(self.i18n.tr("recording.metrics_waiting"))

    def set_stopped(self, session_dir: str):
        self._state = "stopped"
        self._saved_path = session_dir
        self.title.setText(self.i18n.tr("recording.title.stopped"))
        self.metrics.setText(self.i18n.tr("recording.saved", path=session_dir))

    def set_restarting(self):
        self._state = "restarting"
        self.title.setText(self.i18n.tr("recording.title.restarting"))
        self.metrics.setText(self.i18n.tr("recording.restarting"))

    def _apply_texts(self):
        self.btn_stop.setText(self.i18n.tr("recording.btn.stop"))
        self.btn_resume.setText(self.i18n.tr("recording.btn.restart"))
        if self._state == "stopped":
            self.set_stopped(self._saved_path)
        elif self._state == "restarting":
            self.set_restarting()
        else:
            self.set_waiting()


class ParticipantDialog(QDialog):
    def __init__(self, i18n: I18n, parent: QWidget | None = None):
        super().__init__(parent)
        self.i18n = i18n
        self.setWindowTitle(self.i18n.tr("participant.title"))

        root = QVBoxLayout(self)
        form = QFormLayout()

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText(self.i18n.tr("participant.name.placeholder"))
        form.addRow(self.i18n.tr("participant.name.label"), self.name_input)

        self.iin_input = QLineEdit()
        self.iin_input.setPlaceholderText(self.i18n.tr("participant.iin.placeholder"))
        self.iin_input.setMaxLength(12)
        form.addRow(self.i18n.tr("participant.iin.label"), self.iin_input)

        root.addLayout(form)

        self.buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        root.addWidget(self.buttons)

    def values(self) -> dict:
        return {
            "name": self.name_input.text().strip(),
            "iin": self.iin_input.text().strip(),
        }

    def accept(self):
        values = self.values()
        if not values["name"]:
            QMessageBox.warning(
                self,
                self.i18n.tr("participant.validation.title"),
                self.i18n.tr("participant.validation.name"),
            )
            return
        if not (values["iin"].isdigit() and len(values["iin"]) == 12):
            QMessageBox.warning(
                self,
                self.i18n.tr("participant.validation.title"),
                self.i18n.tr("participant.validation.iin"),
            )
            return
        super().accept()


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
        self.central = QWidget()
        self.central_layout = QVBoxLayout(self.central)
        self.central_layout.setContentsMargins(0, 0, 0, 0)
        self.central_layout.setSpacing(0)
        self.setCentralWidget(self.central)

        self.top_bar = QFrame()
        self.top_bar.setObjectName("topBar")
        top_bar_layout = QHBoxLayout(self.top_bar)
        top_bar_layout.setContentsMargins(12, 8, 12, 8)
        top_bar_layout.setSpacing(8)

        self.btn_home_global = QPushButton()
        self.btn_home_global.setObjectName("globalHomeBtn")
        self.btn_home_global.clicked.connect(self._confirm_go_home)
        top_bar_layout.addWidget(self.btn_home_global)
        top_bar_layout.addStretch(1)

        self.top_bar.setStyleSheet("""
            QFrame#topBar {
                background: #0F1116;
                border-bottom: 1px solid rgba(255,255,255,0.10);
            }
            QPushButton#globalHomeBtn {
                background: rgba(255,255,255,0.10);
                color: white;
                border: 1px solid rgba(255,255,255,0.18);
                border-radius: 9px;
                padding: 8px 12px;
                font-weight: 800;
            }
            QPushButton#globalHomeBtn:hover {
                background: rgba(255,255,255,0.18);
            }
        """)

        self.stack = QStackedWidget()
        self.central_layout.addWidget(self.top_bar)
        self.central_layout.addWidget(self.stack, 1)

        self.role_screen = RoleSelectionScreen(self.i18n)
        self.monitor_screen = CortexMonitorScreen(self.i18n)
        self.student_dashboard = StudentDashboard(self.i18n, student_name="Student #5")
        self.teacher_dashboard = TeacherDashboard(self.i18n)

        self.stack.addWidget(self.role_screen)
        self.stack.addWidget(self.monitor_screen)
        self.stack.addWidget(self.student_dashboard)
        self.stack.addWidget(self.teacher_dashboard)
        self.stack.setCurrentWidget(self.role_screen)

        self.recording_panel = RecordingPanel(self.i18n)
        self.student_dashboard.set_recording_panel(self.recording_panel)

        # -------------------------
        # State
        # -------------------------
        self._role = None                 # "student" | "teacher"
        self._source = None               # "headset" | "dataset"
        self._active_headset_id = None
        self._active_session_id = None
        self._participant = None
        self._pending_camera_device = None
        self._recording_ready = False
        self._last_met_packet = None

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
        self.session_recorder = SessionRecorder(
            on_event=lambda text: self.monitor_screen.append(text),
            parent=self,
        )
        self.session_recorder.set_video_output(self.recording_panel.video_widget)
        self.session_recorder.recording_started.connect(self._show_recording_panel)
        self.session_recorder.recording_stopped.connect(self._hide_recording_panel)
        self.session_recorder.metrics_updated.connect(self.recording_panel.set_metrics)
        self.recording_panel.stop_requested.connect(self._stop_active_session)
        self.recording_panel.resume_requested.connect(self._resume_session)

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
        self._participant = None
        self._pending_camera_device = None
        self._recording_ready = False
        self._last_met_packet = None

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
            if not ok and self.session_recorder.active:
                self.session_recorder.stop()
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
            try:
                participant = self._ensure_participant()
                if participant is None:
                    self.monitor_screen.append("[RECORDING] Participant data entry cancelled. Recording was not started.")
                    self._cancel_pending_session()
                    return

                camera_device = self._select_camera_device()
                if camera_device == "cancelled":
                    self.monitor_screen.append("[RECORDING] Camera selection cancelled. Recording was not started.")
                    self._cancel_pending_session()
                    return
                else:
                    self._pending_camera_device = camera_device
                    self._recording_ready = True
                    self.recording_panel.set_waiting()
                    self.recording_panel.set_recording(False)
                    self.recording_panel.show()
                    if self._last_met_packet is not None and not self.session_recorder.active:
                        self._start_recording_from_met()
            except Exception as e:
                self.monitor_screen.append(f"[RECORDING-ERROR] Could not start session recording: {e}")
                self._cancel_pending_session()
                return
            if self._role == "student":
                self.stack.setCurrentWidget(self.student_dashboard)
            if self._role == "teacher":
                self.stack.setCurrentWidget(self.teacher_dashboard)
            return

        # ---- stream ----
        if event_type == "met":
            try:
                self._last_met_packet = data
                if not self.session_recorder.active:
                    if not self._recording_ready:
                        return
                    if not self._start_recording_from_met():
                        return
                self.session_recorder.update_met(data)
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
        self.btn_home_global.setText(self.i18n.tr("home.btn"))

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

    def _show_recording_panel(self, _session_dir: str):
        self.recording_panel.set_waiting()
        self.recording_panel.set_recording(True)
        self.recording_panel.show()

    def _hide_recording_panel(self, session_dir: str):
        self.recording_panel.set_stopped(session_dir)
        self.recording_panel.set_recording(False)
        self.recording_panel.show()

    def _start_recording_from_met(self) -> bool:
        if self._participant is None or not self._recording_ready:
            self.monitor_screen.append("[RECORDING] MET received before participant/camera setup was ready. Waiting...")
            return False

        try:
            self.monitor_screen.append("[RECORDING] First MET packet received. Starting video and metrics recording...")
            self.session_recorder.start(
                session_id=self._active_session_id,
                role=self._role,
                source=self._source,
                headset_id=self._active_headset_id,
                camera_device=self._pending_camera_device,
                participant_name=self._participant["name"],
                participant_iin=self._participant["iin"],
            )
            self._pending_camera_device = None
            self._recording_ready = False
            if self.session_recorder.participant_name:
                self._participant["name"] = self.session_recorder.participant_name
                self.student_dashboard.student_name = self.session_recorder.participant_name
                self.student_dashboard._apply_texts()
            return True
        except Exception as e:
            self.monitor_screen.append(f"[RECORDING-ERROR] Could not start recording from MET: {e}")
            return False

    def _ensure_participant(self):
        if self._participant is not None:
            return self._participant

        dialog = ParticipantDialog(self.i18n, self)
        if dialog.exec() != QDialog.Accepted:
            return None

        self._participant = dialog.values()
        self.student_dashboard.student_name = self._participant["name"]
        self.student_dashboard._apply_texts()
        return self._participant

    def _select_camera_device(self):
        cameras = QMediaDevices.videoInputs()
        if len(cameras) <= 1:
            return cameras[0] if cameras else None

        labels = []
        for idx, camera in enumerate(cameras, start=1):
            name = camera.description() or f"Camera {idx}"
            labels.append(f"{idx}. {name}")

        selected, ok = QInputDialog.getItem(
            self,
            self.i18n.tr("camera.select.title"),
            self.i18n.tr("camera.select.prompt"),
            labels,
            0,
            False,
        )
        if not ok:
            return "cancelled"
        return cameras[labels.index(selected)]

    def _stop_active_session(self):
        self.monitor_screen.append("[SESSION] Stop requested by user.")

        if self._active_session_id:
            try:
                self.cortex.close_session(self._active_session_id)
            except Exception as e:
                self.monitor_screen.append(f"[SESSION-WARN] Could not close Cortex session: {e}")

        if self.session_recorder.active:
            self.session_recorder.stop()

        self.cortex.close()
        self.student_dashboard.set_connected(False)
        self.teacher_dashboard.set_connected(False)
        self.monitor_screen.set_cortex_connected(False)
        self._active_session_id = None

    def _cancel_pending_session(self):
        if self._active_session_id:
            try:
                self.cortex.close_session(self._active_session_id)
            except Exception as e:
                self.monitor_screen.append(f"[SESSION-WARN] Could not close cancelled Cortex session: {e}")
        self._active_session_id = None
        self._pending_camera_device = None
        self._recording_ready = False
        self._last_met_packet = None
        self.stack.setCurrentWidget(self.monitor_screen)

    def _resume_session(self):
        if not self._role or not self._source:
            self.stack.setCurrentWidget(self.role_screen)
            return
        self.recording_panel.set_restarting()
        self.recording_panel.set_recording(False)
        self.stack.setCurrentWidget(self.monitor_screen)
        self.on_connect_clicked()

    def _confirm_go_home(self):
        if self.session_recorder.active or self._active_session_id or self.stack.currentWidget() != self.role_screen:
            answer = QMessageBox.question(
                self,
                self.i18n.tr("home.confirm.title"),
                self.i18n.tr("home.confirm.body"),
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            if answer != QMessageBox.Yes:
                return

        self._go_home()

    def _go_home(self):
        if self.session_recorder.active:
            self.session_recorder.stop()
        if self._active_session_id:
            try:
                self.cortex.close_session(self._active_session_id)
            except Exception as e:
                self.monitor_screen.append(f"[SESSION-WARN] Could not close Cortex session: {e}")
        self.cortex.close()
        self.recording_panel.hide()
        self._active_session_id = None
        self._active_headset_id = None
        self._participant = None
        self._pending_camera_device = None
        self._recording_ready = False
        self._last_met_packet = None
        self.student_dashboard.set_connected(False)
        self.teacher_dashboard.set_connected(False)
        self.monitor_screen.set_cortex_connected(False)
        self.stack.setCurrentWidget(self.role_screen)

    def closeEvent(self, event):
        if self.session_recorder.active or self._active_session_id:
            answer = QMessageBox.question(
                self,
                self.i18n.tr("app.exit.confirm.title"),
                self.i18n.tr("app.exit.confirm.body"),
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            if answer != QMessageBox.Yes:
                event.ignore()
                return

        if self.session_recorder.active:
            self.session_recorder.stop()
        if self._active_session_id:
            try:
                self.cortex.close_session(self._active_session_id)
            except Exception as e:
                self.monitor_screen.append(f"[SESSION-WARN] Could not close Cortex session: {e}")
        self.cortex.close()
        super().closeEvent(event)


def main():
    app = QApplication(sys.argv)
    w = MainWindow()
    w.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
