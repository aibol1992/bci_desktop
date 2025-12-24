from __future__ import annotations

from collections import deque
from typing import Deque, List

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QColor, QPainter
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QSizePolicy, QGridLayout
)
from PySide6.QtCharts import QChart, QChartView, QPieSeries

from app.i18n.i18n import I18n
from app.ui.widgets import card, shadow, CircularGauge, TrendChart


class TeacherDashboard(QWidget):
    def __init__(self, i18n: I18n):
        super().__init__()
        self.i18n = i18n
        self._distribution_data: List[tuple[str, float, str]] = []
        self._status_items: List[tuple[QLabel, str]] = []
        self._connected = False
        self._alert_key = "teacher.alert.body"
        self.att_hist: Deque[float] = deque(maxlen=120)
        self.wl_hist: Deque[float] = deque(maxlen=120)
        self._build_ui()
        self._load_mock_data()
        self.i18n.language_changed.connect(self._apply_texts)
        self._apply_texts()

    def _build_ui(self):
        self.setStyleSheet("""
            QWidget{
                background: #F5F5F7;
                font-family: "Segoe UI";
            }
            QLabel{ background: transparent; }
        """)

        root = QVBoxLayout(self)
        root.setContentsMargins(18, 16, 18, 16)
        root.setSpacing(16)

        header = QFrame()
        header.setMinimumHeight(120)
        header.setStyleSheet("""
            QFrame{
                border-radius: 18px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #7C9CFF, stop:0.55 #9F8CFF, stop:1 #EBA3D9);
            }
            QLabel{ color: white; }
        """)
        shadow(header, blur=20, y=6)

        hl = QHBoxLayout(header)
        hl.setContentsMargins(20, 18, 20, 18)
        hl.setSpacing(12)

        self.lbl_icon = QLabel("🎓")
        self.lbl_icon.setFixedSize(38, 38)
        self.lbl_icon.setAlignment(Qt.AlignCenter)
        self.lbl_icon.setStyleSheet("""
            QLabel{
                background: rgba(255,255,255,0.25);
                border-radius: 19px;
                font-size: 18px;
            }
        """)
        hl.addWidget(self.lbl_icon, 0, Qt.AlignTop)

        header_text = QVBoxLayout()
        header_text.setSpacing(4)

        self.lbl_title = QLabel()
        self.lbl_title.setFont(QFont("Segoe UI", 26, QFont.Bold))
        self.lbl_subtitle = QLabel()
        self.lbl_subtitle.setStyleSheet("color: rgba(255,255,255,0.88);")
        self.lbl_subtitle.setFont(QFont("Segoe UI", 10))
        header_text.addWidget(self.lbl_title)
        header_text.addWidget(self.lbl_subtitle)
        hl.addLayout(header_text)

        hl.addStretch(1)

        status_box = QFrame()
        status_box.setStyleSheet("""
            QFrame{
                background: rgba(255,255,255,0.22);
                border: 1px solid rgba(255,255,255,0.35);
                border-radius: 14px;
            }
            QLabel{ color: white; }
        """)
        sb = QVBoxLayout(status_box)
        sb.setContentsMargins(12, 8, 12, 8)
        sb.setSpacing(2)

        self.lbl_teacher_status_title = QLabel()
        self.lbl_teacher_status_title.setStyleSheet("font-size: 9px; letter-spacing: 0.6px;")
        self.lbl_teacher_status_title.setAlignment(Qt.AlignRight)
        sb.addWidget(self.lbl_teacher_status_title)

        self.lbl_teacher_status = QLabel()
        self.lbl_teacher_status.setStyleSheet("font-weight: 800; font-size: 12px;")
        self.lbl_teacher_status.setAlignment(Qt.AlignRight)
        sb.addWidget(self.lbl_teacher_status)

        hl.addWidget(status_box, 0, Qt.AlignTop)
        root.addWidget(header)

        main = QHBoxLayout()
        main.setSpacing(14)
        root.addLayout(main, 1)

        left = QVBoxLayout()
        left.setSpacing(14)
        main.addLayout(left, 3)

        right = QVBoxLayout()
        right.setSpacing(14)
        main.addLayout(right, 2)

        gauges_row = QHBoxLayout()
        gauges_row.setSpacing(12)
        left.addLayout(gauges_row)

        g1, self.g_att, self.lbl_g_att = self._gauge_card(QColor("#22C55E"))
        g2, self.g_wl, self.lbl_g_wl = self._gauge_card(QColor("#3B82F6"))
        g3, self.g_focus, self.lbl_g_focus = self._gauge_card(QColor("#F97316"))

        gauges_row.addWidget(g1)
        gauges_row.addWidget(g2)
        gauges_row.addWidget(g3)

        trends_row = QHBoxLayout()
        trends_row.setSpacing(12)
        left.addLayout(trends_row, 1)

        trend1, self.ch_att = self._trend_card()
        trend2, self.ch_wl = self._trend_card()
        trends_row.addWidget(trend1, 1)
        trends_row.addWidget(trend2, 1)

        dist_card = card(bg="#FFFFFF", radius=16, border="1px solid rgba(0,0,0,0.06)")
        dl = QVBoxLayout(dist_card)
        dl.setContentsMargins(16, 14, 16, 14)
        dl.setSpacing(10)
        self.lbl_distribution = QLabel()
        self.lbl_distribution.setStyleSheet("color:#111827; font-weight:700; font-size: 11px;")
        dl.addWidget(self.lbl_distribution)

        self.dist_series = QPieSeries()
        dist_chart = QChart()
        dist_chart.legend().setVisible(True)
        dist_chart.legend().setAlignment(Qt.AlignBottom)
        dist_chart.setBackgroundVisible(False)
        dist_chart.addSeries(self.dist_series)

        self.dist_view = QChartView(dist_chart)
        self.dist_view.setRenderHint(QPainter.Antialiasing)
        self.dist_view.setStyleSheet("background: transparent;")
        self.dist_view.setMinimumHeight(240)
        dl.addWidget(self.dist_view, 1)
        right.addWidget(dist_card, 1)

        self.alert = QFrame()
        self.alert.setStyleSheet("""
            QFrame{
                background: #FEF3C7;
                border: 1px solid rgba(245,158,11,0.3);
                border-radius: 12px;
            }
            QLabel{ color:#B45309; font-weight:800; }
        """)
        al = QHBoxLayout(self.alert)
        al.setContentsMargins(12, 8, 12, 8)
        self.lbl_alert_icon = QLabel("⚠️")
        self.lbl_alert_icon.setFixedWidth(22)
        al.addWidget(self.lbl_alert_icon)
        self.lbl_alert = QLabel()
        al.addWidget(self.lbl_alert, 1)
        root.addWidget(self.alert)

        status_card = card(bg="#FFFFFF", radius=16, border="1px solid rgba(0,0,0,0.06)")
        sl = QVBoxLayout(status_card)
        sl.setContentsMargins(16, 14, 16, 14)
        sl.setSpacing(10)

        self.lbl_status_title = QLabel()
        self.lbl_status_title.setStyleSheet("color:#111827; font-weight:700; font-size: 11px;")
        sl.addWidget(self.lbl_status_title)

        self.status_grid = QGridLayout()
        self.status_grid.setSpacing(10)
        sl.addLayout(self.status_grid)

        root.addWidget(status_card)

    def _gauge_card(self, accent: QColor) -> tuple[QFrame, CircularGauge, QLabel]:
        c = card(bg="#FFFFFF", radius=16, border="1px solid rgba(0,0,0,0.06)")
        c.setFixedSize(170, 170)
        lay = QVBoxLayout(c)
        lay.setContentsMargins(12, 10, 12, 10)
        lay.setSpacing(6)

        g = CircularGauge(accent)
        g.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        lay.addWidget(g, 0, Qt.AlignHCenter)

        t = QLabel()
        t.setStyleSheet("color:#6B7280; font-weight:800; letter-spacing: 0.6px; font-size: 10px;")
        t.setAlignment(Qt.AlignHCenter)
        lay.addWidget(t)
        return c, g, t

    def _trend_card(self) -> tuple[QFrame, TrendChart]:
        c = card(bg="#FFFFFF", radius=16, border="1px solid rgba(0,0,0,0.06)")
        lay = QVBoxLayout(c)
        lay.setContentsMargins(16, 14, 16, 14)
        lay.setSpacing(6)
        chart = TrendChart("")
        lay.addWidget(chart)
        return c, chart

    def _load_mock_data(self):
        self.g_att.set_value(0.72)
        self.g_wl.set_value(0.56)
        self.g_focus.set_value(0.68)

        self.ch_att.set_points([35, 42, 50, 58, 64, 62, 66, 70, 73, 71, 74, 78])
        self.ch_wl.set_points([40, 38, 45, 55, 60, 58, 62, 67, 63, 60, 59, 61])

        self._distribution_data = [
            ("teacher.dist.focused", 16, "#22C55E"),
            ("teacher.dist.struggling", 6, "#F97316"),
            ("teacher.dist.offline", 3, "#9CA3AF"),
        ]
        self._render_distribution()

        status_data = [
            ("Student A", "teacher.status.active", "#16A34A", "#ECFDF3"),
            ("Student B", "teacher.status.attention", "#F97316", "#FFF7ED"),
            ("Student C", "teacher.status.offline", "#9CA3AF", "#F3F4F6"),
            ("Student D", "teacher.status.active", "#16A34A", "#ECFDF3"),
            ("Student E", "teacher.status.attention", "#F97316", "#FFF7ED"),
            ("Student F", "teacher.status.active", "#16A34A", "#ECFDF3"),
        ]
        self._build_status_grid(status_data)

    def set_connected(self, ok: bool):
        self._connected = bool(ok)
        self._apply_texts()

    def update_from_met(self, met_list: list):
        if not isinstance(met_list, (list, tuple)) or len(met_list) < 13:
            return

        attention = float(met_list[1]) if met_list[0] else 0.0
        eng = float(met_list[3]) if met_list[2] else 0.0
        rel = float(met_list[9]) if met_list[8] else 0.0

        workload = eng
        drowsy = rel

        self.g_att.set_value(attention)
        self.g_wl.set_value(workload)
        self.g_focus.set_value(drowsy)

        self.att_hist.append(attention * 100.0)
        self.wl_hist.append(workload * 100.0)

        self.ch_att.set_points(list(self.att_hist)[-60:])
        self.ch_wl.set_points(list(self.wl_hist)[-60:])

        if attention * 100 <= 30:
            self._alert_key = "teacher.alert.low_attention"
        elif drowsy * 100 >= 70:
            self._alert_key = "teacher.alert.high_drowsy"
        else:
            self._alert_key = "teacher.alert.body"
        self.lbl_alert.setText(self.i18n.tr(self._alert_key))

    def _render_distribution(self):
        self.dist_series.clear()
        for label_key, value, color in self._distribution_data:
            slice_ = self.dist_series.append(self.i18n.tr(label_key), value)
            slice_.setBrush(QColor(color))
            slice_.setLabelVisible(True)

    def _build_status_grid(self, items: List[tuple[str, str, str, str]]):
        while self.status_grid.count():
            item = self.status_grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        self._status_items = []
        for idx, (name, status_key, color, bg) in enumerate(items):
            card_frame = QFrame()
            card_frame.setStyleSheet(f"""
                QFrame{{
                    background:{bg};
                    border-radius: 12px;
                    border: 1px solid rgba(0,0,0,0.05);
                }}
                QLabel{{ background: transparent; }}
            """)
            lay = QVBoxLayout(card_frame)
            lay.setContentsMargins(10, 8, 10, 8)
            lay.setSpacing(4)

            lbl_name = QLabel(name)
            lbl_name.setStyleSheet("color:#111827; font-weight:700; font-size: 11px;")
            lay.addWidget(lbl_name)

            lbl_status = QLabel()
            lbl_status.setStyleSheet(f"color:{color}; font-weight:800; font-size: 10px;")
            lay.addWidget(lbl_status)
            self._status_items.append((lbl_status, status_key))

            row = idx // 3
            col = idx % 3
            self.status_grid.addWidget(card_frame, row, col)

    def _apply_texts(self):
        self.lbl_title.setText(self.i18n.tr("teacher.title"))
        self.lbl_subtitle.setText(self.i18n.tr("teacher.subtitle"))
        self.lbl_g_att.setText(self.i18n.tr("metric.attention").upper())
        self.lbl_g_wl.setText(self.i18n.tr("metric.workload").upper())
        self.lbl_g_focus.setText(self.i18n.tr("metric.drowsiness").upper())
        self.lbl_teacher_status_title.setText(self.i18n.tr("teacher.status_title").upper())
        self.lbl_teacher_status.setText(
            self.i18n.tr("teacher.status.connected")
            if self._connected
            else self.i18n.tr("teacher.status.disconnected")
        )
        self.ch_att.set_title(self.i18n.tr("teacher.attention_trend"))
        self.ch_wl.set_title(self.i18n.tr("teacher.workload_trend"))
        self.lbl_distribution.setText(self.i18n.tr("teacher.student_distribution"))
        self.lbl_status_title.setText(self.i18n.tr("teacher.student_status"))
        self.lbl_alert.setText(self.i18n.tr(self._alert_key))
        self._render_distribution()
        for lbl, key in self._status_items:
            lbl.setText(self.i18n.tr(key))
