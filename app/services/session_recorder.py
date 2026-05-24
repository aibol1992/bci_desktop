from __future__ import annotations

import csv
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Optional

from PySide6.QtCore import QObject, QTimer, QUrl, Signal
from PySide6.QtMultimedia import (
    QCamera,
    QMediaCaptureSession,
    QMediaDevices,
    QMediaFormat,
    QMediaRecorder,
)


class SessionRecorder(QObject):
    """
    Records the default camera and writes the latest MET-derived metrics once per
    second for the active learning session.
    """
    recording_started = Signal(str)
    recording_stopped = Signal(str)
    metrics_updated = Signal(dict)

    def __init__(
        self,
        output_root: str | Path = "recordings",
        on_event: Optional[Callable[[str], None]] = None,
        parent: Optional[QObject] = None,
    ):
        super().__init__(parent)
        self.output_root = Path(output_root)
        self.on_event = on_event or (lambda _text: None)

        self.session_dir: Optional[Path] = None
        self.video_path: Optional[Path] = None
        self.metrics_path: Optional[Path] = None

        self._capture_session: Optional[QMediaCaptureSession] = None
        self._camera: Optional[QCamera] = None
        self._recorder: Optional[QMediaRecorder] = None
        self._csv_file = None
        self._writer: Optional[csv.writer] = None
        self._started_at: Optional[datetime] = None
        self._latest_metrics: Optional[dict[str, Any]] = None
        self._video_output = None

        self._timer = QTimer(self)
        self._timer.setInterval(1000)
        self._timer.timeout.connect(self._write_metrics_tick)

    @property
    def active(self) -> bool:
        return self._started_at is not None

    @property
    def participant_name(self) -> str | None:
        return getattr(self, "_participant_name", None)

    @property
    def participant_iin(self) -> str | None:
        return getattr(self, "_participant_iin", None)

    def start(
        self,
        *,
        session_id: str | None,
        role: str | None,
        source: str | None,
        headset_id: str | None,
        camera_device=None,
        participant_name: str | None = None,
        participant_iin: str | None = None,
    ) -> Path:
        if self.active and self.session_dir is not None:
            return self.session_dir

        started_at = datetime.now()
        stamp = started_at.strftime("%Y%m%d_%H%M%S")
        safe_session_id = str(session_id or "unknown").replace("/", "_").replace("\\", "_")
        participant_dir, resolved_name, resolved_iin = self._resolve_participant(
            participant_name,
            participant_iin,
            started_at,
        )
        self.session_dir = participant_dir / f"session_{stamp}_{safe_session_id}"
        self.session_dir.mkdir(parents=True, exist_ok=True)

        self.video_path = self.session_dir / "camera.mp4"
        self.metrics_path = self.session_dir / "metrics.csv"
        self._started_at = started_at
        self._latest_metrics = None

        self._csv_file = self.metrics_path.open("w", newline="", encoding="utf-8")
        self._writer = csv.writer(self._csv_file)
        self._writer.writerow(
            [
                "timestamp",
                "elapsed_seconds",
                "session_id",
                "role",
                "source",
                "headset_id",
                "participant_name",
                "participant_iin",
                "attention",
                "workload",
                "drowsiness",
                "raw_met",
            ]
        )
        self._csv_file.flush()

        self._session_id = session_id
        self._role = role
        self._source = source
        self._headset_id = headset_id
        self._participant_name = resolved_name
        self._participant_iin = resolved_iin
        self._write_session_info(started_at)

        try:
            self._start_camera(camera_device)
        except Exception as exc:
            self.on_event(f"[RECORDING-WARN] Camera could not start. Metrics CSV will still be saved: {exc}")
        self._timer.start()
        self.on_event(f"[RECORDING] Session folder: {self.session_dir.resolve()}")
        self.recording_started.emit(str(self.session_dir.resolve()))
        return self.session_dir

    def update_met(self, met_list: Any) -> None:
        metrics = self._extract_metrics(met_list)
        if metrics is not None:
            self._latest_metrics = metrics
            self.metrics_updated.emit(metrics)

    def set_video_output(self, video_output) -> None:
        self._video_output = video_output
        if self._capture_session is not None and self._video_output is not None:
            self._capture_session.setVideoOutput(self._video_output)

    def stop(self) -> None:
        self._timer.stop()

        if self._recorder is not None:
            try:
                self._recorder.stop()
            except Exception as exc:
                self.on_event(f"[RECORDING-WARN] Could not stop recorder: {exc}")

        if self._camera is not None:
            try:
                self._camera.stop()
            except Exception as exc:
                self.on_event(f"[RECORDING-WARN] Could not stop camera: {exc}")

        if self._csv_file is not None:
            try:
                self._csv_file.flush()
                self._csv_file.close()
            except Exception as exc:
                self.on_event(f"[RECORDING-WARN] Could not close metrics file: {exc}")

        if self.session_dir is not None:
            self.on_event(f"[RECORDING] Stopped. Files saved in: {self.session_dir.resolve()}")
            self.recording_stopped.emit(str(self.session_dir.resolve()))

        self._capture_session = None
        self._camera = None
        self._recorder = None
        self._csv_file = None
        self._writer = None
        self._started_at = None
        self._latest_metrics = None

    def _start_camera(self, camera_device=None) -> None:
        if self.video_path is None:
            return

        camera_device = camera_device or QMediaDevices.defaultVideoInput()
        if camera_device.isNull():
            self.on_event("[RECORDING-WARN] No camera found. Metrics CSV will still be saved.")
            return

        self._capture_session = QMediaCaptureSession(self)
        self._camera = QCamera(camera_device, self)
        self._recorder = QMediaRecorder(self)

        media_format = QMediaFormat()
        media_format.setFileFormat(QMediaFormat.MPEG4)
        self._recorder.setMediaFormat(media_format)
        self._recorder.setOutputLocation(QUrl.fromLocalFile(str(self.video_path.resolve())))

        self._capture_session.setCamera(self._camera)
        self._capture_session.setRecorder(self._recorder)
        if self._video_output is not None:
            self._capture_session.setVideoOutput(self._video_output)

        self._recorder.errorOccurred.connect(
            lambda _error, message: self.on_event(f"[RECORDING-ERROR] {message}")
        )

        self._camera.start()
        self._recorder.record()
        self.on_event(f"[RECORDING] Camera video: {self.video_path.resolve()}")

    def _write_metrics_tick(self) -> None:
        if self._writer is None or self._csv_file is None or self._started_at is None:
            return

        now = datetime.now()
        elapsed = int((now - self._started_at).total_seconds())
        metrics = self._latest_metrics or {
            "attention": "",
            "workload": "",
            "drowsiness": "",
            "raw_met": "",
        }

        self._writer.writerow(
            [
                now.isoformat(timespec="seconds"),
                elapsed,
                self._session_id,
                self._role,
                self._source,
                self._headset_id,
                self._participant_name,
                self._participant_iin,
                metrics.get("attention", ""),
                metrics.get("workload", ""),
                metrics.get("drowsiness", ""),
                metrics.get("raw_met", ""),
            ]
        )
        self._csv_file.flush()

    def _extract_metrics(self, met_list: Any) -> Optional[dict[str, Any]]:
        if not isinstance(met_list, (list, tuple)) or len(met_list) < 13:
            return None

        attention = float(met_list[1]) if met_list[0] else 0.0
        workload = float(met_list[3]) if met_list[2] else 0.0
        drowsiness = float(met_list[9]) if met_list[8] else 0.0

        return {
            "attention": round(attention * 100.0, 2),
            "workload": round(workload * 100.0, 2),
            "drowsiness": round(drowsiness * 100.0, 2),
            "raw_met": json.dumps(list(met_list), ensure_ascii=False),
        }

    def _participant_dir(self, iin: str | None) -> Path:
        safe_iin = self._safe_path_part(iin or "unknown_iin")
        return self.output_root / safe_iin

    def _safe_path_part(self, value: str) -> str:
        value = value.strip().replace(" ", "_")
        value = re.sub(r"[^0-9A-Za-zА-Яа-яЁёӘәІіҢңҒғҮүҰұҚқӨөҺһ_-]+", "", value)
        return value[:80] or "unknown"

    def _resolve_participant(
        self,
        name: str | None,
        iin: str | None,
        now: datetime,
    ) -> tuple[Path, str | None, str | None]:
        participant_dir = self._participant_dir(iin)
        participant_dir.mkdir(parents=True, exist_ok=True)

        metadata_path = participant_dir / "participant.json"
        entered_name = (name or "").strip()
        safe_iin = self._safe_path_part(iin or "unknown_iin")
        metadata = {
            "iin": safe_iin,
            "name": entered_name,
            "aliases": [],
            "created_at": now.isoformat(timespec="seconds"),
            "updated_at": now.isoformat(timespec="seconds"),
        }

        if metadata_path.exists():
            try:
                existing = json.loads(metadata_path.read_text(encoding="utf-8"))
                if isinstance(existing, dict):
                    metadata.update(existing)
            except Exception:
                pass

        canonical_name = (metadata.get("name") or entered_name or "").strip()
        if entered_name and canonical_name and entered_name != canonical_name:
            aliases = metadata.get("aliases")
            if not isinstance(aliases, list):
                aliases = []
            if entered_name not in aliases:
                aliases.append(entered_name)
            metadata["aliases"] = aliases
        elif entered_name and not canonical_name:
            metadata["name"] = entered_name
            canonical_name = entered_name

        metadata["iin"] = safe_iin
        metadata["updated_at"] = now.isoformat(timespec="seconds")
        metadata_path.write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return participant_dir, canonical_name or entered_name, safe_iin

    def _write_session_info(self, started_at: datetime) -> None:
        if self.session_dir is None:
            return

        info = {
            "started_at": started_at.isoformat(timespec="seconds"),
            "session_id": self._session_id,
            "role": self._role,
            "source": self._source,
            "headset_id": self._headset_id,
            "participant_name": self._participant_name,
            "participant_iin": self._participant_iin,
        }
        (self.session_dir / "session_info.json").write_text(
            json.dumps(info, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        (self.session_dir / "session_started_at.txt").write_text(
            started_at.isoformat(timespec="seconds"),
            encoding="utf-8",
        )
