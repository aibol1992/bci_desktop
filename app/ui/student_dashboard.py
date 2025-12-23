from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Deque, List

from PySide6.QtCore import Qt, QTimer, QRectF
from PySide6.QtGui import QFont, QPainter, QPen, QColor
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QTextEdit,
    QSizePolicy, QGraphicsDropShadowEffect
)

from PySide6.QtCharts import QChart, QChartView, QLineSeries, QValueAxis


# -------------------------
# Helpers
# -------------------------
def shadow(widget: QWidget, blur=18, y=5):
    fx = QGraphicsDropShadowEffect()
    fx.setBlurRadius(blur)
    fx.setOffset(0, y)
    fx.setColor(QColor(0, 0, 0, 35))
    widget.setGraphicsEffect(fx)


def hline(color="#E5E7EB") -> QFrame:
    f = QFrame()
    f.setFrameShape(QFrame.HLine)
    f.setStyleSheet(f"QFrame{{border:none; border-top:1px solid {color};}}")
    return f


def card(bg="#FFFFFF", radius=18) -> QFrame:
    f = QFrame()
    f.setObjectName("Card")
    f.setStyleSheet(f"""
        QFrame#Card {{
            background: {bg};
            border-radius: {radius}px;
            border: 1px solid rgba(0,0,0,0.04);
        }}
        QLabel{{ background: transparent; }}
    """)
    shadow(f)
    return f


def pill_label(text: str, color="#16A34A") -> QLabel:
    lbl = QLabel(text)
    lbl.setStyleSheet(f"""
        QLabel {{
            padding: 4px 10px;
            border-radius: 12px;
            background: rgba(22,163,74,0.10);
            color: {color};
            font-weight: 700;
        }}
    """)
    return lbl


# -------------------------
# Gauge
# -------------------------
class CircularGauge(QWidget):
    def __init__(self, accent: QColor):
        super().__init__()
        self.accent = accent
        self.value = 0.0
        self.setFixedSize(150, 150)

    def set_value(self, v01: float):
        self.value = max(0.0, min(1.0, float(v01)))
        self.update()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), Qt.transparent)

        rect = QRectF(12, 12, self.width() - 24, self.height() - 24)

        base = QPen(QColor("#E5E7EB"))
        base.setWidth(14)
        base.setCapStyle(Qt.RoundCap)
        p.setPen(base)
        p.drawArc(rect, 90 * 16, -360 * 16)

        prog = QPen(self.accent)
        prog.setWidth(14)
        prog.setCapStyle(Qt.RoundCap)
        p.setPen(prog)
        p.drawArc(rect, 90 * 16, int(-360 * 16 * self.value))

        p.setPen(QColor("#111827"))
        f = QFont("Segoe UI", 20)
        f.setBold(True)
        p.setFont(f)
        p.drawText(self.rect(), Qt.AlignCenter, f"{int(self.value*100)}%")


def gauge_card(title: str, accent: QColor) -> tuple[QFrame, CircularGauge]:
    c = card(bg="#FFFFFF", radius=18)
    c.setFixedSize(220, 190)

    lay = QVBoxLayout(c)
    lay.setContentsMargins(14, 12, 14, 12)
    lay.setSpacing(8)

    g = CircularGauge(accent)
    g.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
    lay.addWidget(g, 0, Qt.AlignHCenter)

    t = QLabel(title.upper())
    t.setStyleSheet("color:#6B7280; font-weight:800; letter-spacing: 1px;")
    t.setAlignment(Qt.AlignHCenter)
    lay.addWidget(t)

    return c, g


# -------------------------
# Trend chart (looks like ref)
# -------------------------
class TrendChart(QWidget):
    def __init__(self, title: str):
        super().__init__()
        self.series = QLineSeries()

        chart = QChart()
        chart.legend().hide()
        chart.setBackgroundVisible(False)
        chart.setPlotAreaBackgroundVisible(False)
        chart.addSeries(self.series)

        self.ax_x = QValueAxis()
        self.ax_x.setRange(0, 60)
        self.ax_x.setLabelsVisible(False)
        self.ax_x.setGridLineVisible(False)

        self.ax_y = QValueAxis()
        self.ax_y.setRange(0, 100)
        self.ax_y.setTickCount(3)
        self.ax_y.setLabelsVisible(True)
        self.ax_y.setLabelFormat("%d")
        self.ax_y.setGridLineVisible(True)
        self.ax_y.setMinorGridLineVisible(False)

        chart.addAxis(self.ax_x, Qt.AlignBottom)
        chart.addAxis(self.ax_y, Qt.AlignLeft)
        self.series.attachAxis(self.ax_x)
        self.series.attachAxis(self.ax_y)

        self.view = QChartView(chart)
        self.view.setRenderHint(QPainter.Antialiasing)
        self.view.setStyleSheet("background: transparent;")

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(6)

        lbl = QLabel(title)
        lbl.setStyleSheet("color:#111827; font-weight:800;")
        root.addWidget(lbl)

        self.view.setMinimumHeight(85)
        root.addWidget(self.view)

    def set_points(self, ys: List[float]):
        self.series.clear()
        n = min(60, len(ys))
        start = len(ys) - n
        for i in range(n):
            self.series.append(i, float(ys[start + i]))


# -------------------------
# Dashboard
# -------------------------
@dataclass
class LiveState:
    connected: bool = False
    updates: int = 0
    seconds: int = 0


class StudentDashboard(QWidget):
    """
    MET mapping:
      attention = met[1]
      workload  = met[3] (eng)
      drowsy    = met[9] (rel)  (proxy)
    """
    def __init__(self, student_name: str = "Student #5"):
        super().__init__()
        self.student_name = student_name
        self.state = LiveState()

        self.att_hist: Deque[float] = deque(maxlen=120)
        self.wl_hist: Deque[float] = deque(maxlen=120)
        self.dr_hist: Deque[float] = deque(maxlen=120)

        self._build_ui()

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(1000)

    def _build_ui(self):
        # ✅ Light theme like reference
        self.setStyleSheet("""
            QWidget{
                background: #F2F3F5;
                font-family: "Segoe UI";
            }
            QLabel{ background: transparent; }
        """)

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(14)

        # Header (gradient)
        header = QFrame()
        header.setMinimumHeight(120)
        header.setStyleSheet("""
            QFrame{
                border-radius: 22px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #9AA7FF, stop:0.55 #B58BFF, stop:1 #F5A3C7);
            }
            QLabel{ color: white; }
        """)
        shadow(header, blur=22, y=6)

        hl = QVBoxLayout(header)
        hl.setContentsMargins(22, 18, 22, 18)
        hl.setSpacing(6)

        title = QLabel("NeuroTeach Analytics")
        title.setFont(QFont("Segoe UI", 28, QFont.Bold))
        sub = QLabel(f"{self.student_name} • Real-time cognitive monitoring")
        sub.setStyleSheet("color: rgba(255,255,255,0.88);")
        sub.setFont(QFont("Segoe UI", 10))
        hl.addWidget(title)
        hl.addWidget(sub)
        root.addWidget(header)

        # Main row: left block + right block
        main = QHBoxLayout()
        main.setSpacing(14)
        root.addLayout(main, 1)

        left = QVBoxLayout()
        left.setSpacing(14)
        main.addLayout(left, 3)

        right = QVBoxLayout()
        right.setSpacing(14)
        main.addLayout(right, 2)

        # --- Top line (left): student info + gauges ---
        top = QHBoxLayout()
        top.setSpacing(14)
        left.addLayout(top)

        # Student info (two small cards inside one block like ref)
        info_block = card(bg="#FFFFFF", radius=18)
        info_block.setFixedWidth(340)
        ib = QVBoxLayout(info_block)
        ib.setContentsMargins(12, 12, 12, 12)
        ib.setSpacing(10)

        # Row with 2 mini cards
        row = QHBoxLayout()
        row.setSpacing(10)
        ib.addLayout(row)

        mini1 = QFrame()
        mini1.setStyleSheet("""
            QFrame{ background:#F8FAFC; border:1px solid rgba(0,0,0,0.05); border-radius:14px; }
            QLabel{ color:#111827; }
        """)
        m1 = QVBoxLayout(mini1)
        m1.setContentsMargins(12, 10, 12, 10)
        m1.setSpacing(6)

        name = QLabel(f"{self.student_name} — Learner")
        name.setFont(QFont("Segoe UI", 11, QFont.Bold))
        m1.addWidget(name)

        self.lbl_role = QLabel("Role: Learner")
        self.lbl_role.setStyleSheet("color:#6B7280;")
        m1.addWidget(self.lbl_role)

        self.lbl_sess = QLabel("Session: 0s")
        self.lbl_sess.setStyleSheet("color:#6B7280;")
        m1.addWidget(self.lbl_sess)

        row.addWidget(mini1, 1)

        mini2 = QFrame()
        mini2.setStyleSheet("""
            QFrame{ background:#F8FAFC; border:1px solid rgba(0,0,0,0.05); border-radius:14px; }
        """)
        m2 = QVBoxLayout(mini2)
        m2.setContentsMargins(12, 10, 12, 10)
        m2.setSpacing(8)

        self.lbl_conn = QLabel("Disconnected")
        self.lbl_conn.setStyleSheet("color:#DC2626; font-weight:900;")
        m2.addWidget(self.lbl_conn)

        self.lbl_updates = QLabel("0 updates")
        self.lbl_updates.setStyleSheet("color:#6B7280;")
        m2.addWidget(self.lbl_updates)

        row.addWidget(mini2, 1)

        top.addWidget(info_block)

        # Gauges (3 cards)
        g_row = QHBoxLayout()
        g_row.setSpacing(14)

        g1_card, self.g_att = gauge_card("Attention", QColor("#22C55E"))
        g2_card, self.g_wl = gauge_card("Workload", QColor("#3B82F6"))
        g3_card, self.g_dr = gauge_card("Drowsiness", QColor("#EF4444"))

        g_row.addWidget(g1_card)
        g_row.addWidget(g2_card)
        g_row.addWidget(g3_card)

        top.addLayout(g_row, 1)

        # --- Trends big card (no mini cards) ---
        trends = card(bg="#FFFFFF", radius=18)
        tl = QVBoxLayout(trends)
        tl.setContentsMargins(18, 16, 18, 16)
        tl.setSpacing(12)

        t_title = QLabel("Cognitive Trends (last minute)")
        t_title.setFont(QFont("Segoe UI", 11, QFont.Bold))
        t_title.setStyleSheet("color:#111827;")
        tl.addWidget(t_title)

        self.ch_att = TrendChart("Attention")
        self.ch_wl = TrendChart("Workload")
        self.ch_dr = TrendChart("Drowsiness")

        tl.addWidget(self.ch_att)
        tl.addWidget(self.ch_wl)
        tl.addWidget(self.ch_dr)

        left.addWidget(trends, 1)

        # --- Right: Insights card ---
        rec = card(bg="#FFFFFF", radius=18)
        rl = QVBoxLayout(rec)
        rl.setContentsMargins(18, 16, 18, 16)
        rl.setSpacing(10)

        head = QHBoxLayout()
        head.setSpacing(8)

        rec_title = QLabel("Recommendations & Insights")
        rec_title.setFont(QFont("Segoe UI", 11, QFont.Bold))
        rec_title.setStyleSheet("color:#111827;")
        head.addWidget(rec_title)

        head.addStretch(1)

        self.lbl_state = QLabel("Needs attention • Take action")
        self.lbl_state.setStyleSheet("color:#DC2626; font-weight:900;")
        head.addWidget(self.lbl_state)

        rl.addLayout(head)

        self.rec_box = QTextEdit()
        self.rec_box.setReadOnly(True)
        self.rec_box.setStyleSheet("""
            QTextEdit{
                background: #EEF2FF;
                border: 1px solid rgba(59,130,246,0.25);
                border-radius: 16px;
                padding: 12px;
                color: #111827;
                font-size: 11px;
            }
        """)
        self.rec_box.setText(
            "• Immediate Action Recommended\n"
            "Take a 5-minute break immediately\n"
            "Drink water and stretch your body\n"
            "Walk around for 2–3 minutes"
        )
        rl.addWidget(self.rec_box, 1)

        right.addWidget(rec, 1)

        # --- Bottom warning bar ---
        self.alert = QFrame()
        self.alert.setStyleSheet("""
            QFrame{
                background: #F7E7C6;
                border: 1px solid rgba(0,0,0,0.06);
                border-radius: 14px;
            }
            QLabel{ color:#C56A00; font-weight:900; }
        """)
        al = QHBoxLayout(self.alert)
        al.setContentsMargins(14, 10, 14, 10)
        self.lbl_alert = QLabel("Attention drop detected! Take a short break.")
        al.addWidget(self.lbl_alert)
        root.addWidget(self.alert)

    # ---------------- API from main.py ----------------
    def set_connected(self, ok: bool):
        self.state.connected = bool(ok)
        if ok:
            self.lbl_conn.setText("Connected")
            self.lbl_conn.setStyleSheet("color:#16A34A; font-weight:900;")
        else:
            self.lbl_conn.setText("Disconnected")
            self.lbl_conn.setStyleSheet("color:#DC2626; font-weight:900;")

    def update_from_met(self, met_list: list):
        if not isinstance(met_list, (list, tuple)) or len(met_list) < 13:
            return

        attention = float(met_list[1]) if met_list[0] else 0.0
        eng = float(met_list[3]) if met_list[2] else 0.0
        rel = float(met_list[9]) if met_list[8] else 0.0

        workload = eng
        drowsy = rel

        # gauges
        self.g_att.set_value(attention)
        self.g_wl.set_value(workload)
        self.g_dr.set_value(drowsy)

        # history
        self.att_hist.append(attention * 100.0)
        self.wl_hist.append(workload * 100.0)
        self.dr_hist.append(drowsy * 100.0)

        self.state.updates += 1
        self.lbl_updates.setText(f"{self.state.updates} updates")

        # charts
        self.ch_att.set_points(list(self.att_hist)[-60:])
        self.ch_wl.set_points(list(self.wl_hist)[-60:])
        self.ch_dr.set_points(list(self.dr_hist)[-60:])

        self._insights(attention, workload, drowsy)

    # ---------------- internals ----------------
    def _tick(self):
        if self.state.connected:
            self.state.seconds += 1
        self.lbl_sess.setText(f"Session: {self.state.seconds}s")

    def _insights(self, att: float, wl: float, dr: float):
        attp = int(att * 100)
        drp = int(dr * 100)

        if attp <= 25:
            self.lbl_state.setText("Needs attention • Take action")
            self.rec_box.setText(
                "• Immediate Action Recommended\n"
                f"Low attention detected: {attp}%\n"
                "Take a 5-minute break immediately\n"
                "Change study environment\n"
                "When returning, start with easier tasks"
            )
            self.lbl_alert.setText("⚠️ Attention drop detected! Take a short break.")
        elif drp >= 70:
            self.lbl_state.setText("Needs attention • Take action")
            self.rec_box.setText(
                "• Immediate Action Recommended\n"
                f"Critical levels detected: Drowsiness {drp}%\n"
                "Stand up and stretch\n"
                "Drink water\n"
                "Walk around for 2–3 minutes"
            )
            self.lbl_alert.setText("⚠️ Drowsiness is high. Consider a short break.")
        else:
            self.lbl_state.setText("Stable")
            self.rec_box.setText(
                "• Looks stable\n"
                "Keep going\n"
                "Maintain comfortable pace\n"
                "If you feel tired, take a short break"
            )
            self.lbl_alert.setText("No alerts.")
