from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QTextEdit, QHBoxLayout, QFrame


class CortexMonitorScreen(QWidget):
    def __init__(self):
        super().__init__()

        root = QVBoxLayout(self)
        root.setContentsMargins(18, 18, 18, 18)
        root.setSpacing(12)

        # Header (nice gradient)
        header = QFrame()
        header.setObjectName("header")
        hl = QVBoxLayout(header)
        hl.setContentsMargins(16, 12, 16, 12)
        hl.setSpacing(6)

        self.title = QLabel("Cortex & Headset Monitor")
        self.title.setObjectName("title")
        self.title.setAlignment(Qt.AlignLeft)

        status_row = QHBoxLayout()
        status_row.setSpacing(18)

        self.lbl_cortex = QLabel("Cortex: ❌ Disconnected")
        self.lbl_cortex.setObjectName("status")

        self.lbl_headset = QLabel("Headset: —")
        self.lbl_headset.setObjectName("status")

        status_row.addWidget(self.lbl_cortex)
        status_row.addWidget(self.lbl_headset)
        status_row.addStretch(1)

        hl.addWidget(self.title)
        hl.addLayout(status_row)

        root.addWidget(header)

        # Log box
        self.log = QTextEdit()
        self.log.setObjectName("log")
        self.log.setReadOnly(True)
        root.addWidget(self.log, 1)

        # Buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        self.btn_connect = QPushButton("Connect to Cortex")
        self.btn_connect.setObjectName("btnPrimary")

        self.btn_query = QPushButton("Query Headsets")
        self.btn_query.setObjectName("btnSecondary")
        self.btn_query.setEnabled(False)

        btn_row.addWidget(self.btn_connect)
        btn_row.addWidget(self.btn_query)
        btn_row.addStretch(1)

        root.addLayout(btn_row)

        # Global style
        self.setStyleSheet("""
        QWidget { font-family: Segoe UI; background: #0F1116; }

        QFrame#header {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 #5B6CFF, stop:1 #B46BFF);
            border-radius: 14px;
        }

        QLabel#title {
            color: white;
            font-size: 22px;
            font-weight: 900;
        }

        QLabel#status {
            color: rgba(255,255,255,0.92);
            font-size: 13px;
            font-weight: 600;
        }

        QTextEdit#log {
            background: #0B1220;
            color: #E5E7EB;
            border: 1px solid rgba(255,255,255,0.08);
            border-radius: 14px;
            padding: 10px;
            font-size: 12px;
        }

        QPushButton#btnPrimary {
            background: #5B6CFF;
            color: white;
            border: none;
            border-radius: 12px;
            padding: 10px 14px;
            font-weight: 800;
        }
        QPushButton#btnPrimary:hover {
            background: #4457FF;
        }

        QPushButton#btnSecondary {
            background: rgba(255,255,255,0.10);
            color: rgba(255,255,255,0.92);
            border: 1px solid rgba(255,255,255,0.15);
            border-radius: 12px;
            padding: 10px 14px;
            font-weight: 700;
        }
        QPushButton#btnSecondary:disabled {
            color: rgba(255,255,255,0.35);
            border: 1px solid rgba(255,255,255,0.08);
        }
        """)

    def append(self, text: str):
        self.log.append(text)

    def set_cortex_connected(self, ok: bool):
        self.lbl_cortex.setText("Cortex: ✅ Connected" if ok else "Cortex: ❌ Disconnected")
        self.btn_query.setEnabled(ok)

    def set_headset_status(self, text: str):
        self.lbl_headset.setText(f"Headset: {text}")
