from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Deque, List

from PySide6.QtCore import Qt, QTimer, QRectF, QMargins
from PySide6.QtGui import QFont, QPainter, QPen, QColor
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QTextEdit,
    QSizePolicy, QGraphicsDropShadowEffect
)

from PySide6.QtCharts import QChart, QChartView, QLineSeries, QValueAxis

from app.i18n.i18n import I18n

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


def card(bg="#FFFFFF", radius=18, border="1px solid rgba(0,0,0,0.04)") -> QFrame:
    f = QFrame()
    f.setObjectName("Card")
    f.setStyleSheet(f"""
        QFrame#Card {{
            background: {bg};
            border-radius: {radius}px;
            border: {border};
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
        self.setFixedSize(120, 120)

    def set_value(self, v01: float):
        self.value = max(0.0, min(1.0, float(v01)))
        self.update()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), Qt.transparent)

        rect = QRectF(10, 10, self.width() - 20, self.height() - 20)

        base = QPen(QColor("#E5E7EB"))
        base.setWidth(10)
        base.setCapStyle(Qt.RoundCap)
        p.setPen(base)
        p.drawArc(rect, 90 * 16, -360 * 16)

        prog = QPen(self.accent)
        prog.setWidth(10)
        prog.setCapStyle(Qt.RoundCap)
        p.setPen(prog)
        p.drawArc(rect, 90 * 16, int(-360 * 16 * self.value))

        p.setPen(QColor("#111827"))
        f = QFont("Segoe UI", 18)
        f.setBold(True)
        p.setFont(f)
        p.drawText(self.rect(), Qt.AlignCenter, f"{int(self.value*100)}%")


def gauge_card(title: str, accent: QColor) -> tuple[QFrame, CircularGauge, QLabel]:
    c = card(bg="#FFFFFF", radius=16, border="1px solid rgba(0,0,0,0.06)")
    c.setFixedSize(160, 170)

    lay = QVBoxLayout(c)
    lay.setContentsMargins(12, 10, 12, 10)
    lay.setSpacing(6)

    g = CircularGauge(accent)
    g.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
    lay.addWidget(g, 0, Qt.AlignHCenter)

    t = QLabel(title.upper())
    t.setStyleSheet("color:#6B7280; font-weight:800; letter-spacing: 0.6px; font-size: 10px;")
    t.setAlignment(Qt.AlignHCenter)
    lay.addWidget(t)

    return c, g, t


# -------------------------
# Trend chart (looks like ref)
# -------------------------
class TrendChart(QWidget):
    def __init__(self, title: str):
        super().__init__()
        self.series = QLineSeries()
        self.series.setColor(QColor("#4F6BFF"))
        self.series.setPen(QPen(QColor("#4F6BFF"), 2.2))

        chart = QChart()
        chart.legend().hide()
        chart.setBackgroundVisible(False)
        chart.setPlotAreaBackgroundVisible(True)
        chart.setPlotAreaBackgroundBrush(QColor("#FFFFFF"))
        chart.setBackgroundRoundness(0)
        chart.setMargins(QMargins(0, 0, 0, 0))
        chart.addSeries(self.series)

        self.ax_x = QValueAxis()
        self.ax_x.setRange(0, 60)
        self.ax_x.setLabelsVisible(False)
        self.ax_x.setGridLineVisible(False)
        self.ax_x.setLineVisible(False)

        self.ax_y = QValueAxis()
        self.ax_y.setRange(0, 100)
        self.ax_y.setTickCount(3)
        self.ax_y.setLabelsVisible(True)
        self.ax_y.setLabelFormat("%d")
        self.ax_y.setGridLineVisible(True)
        self.ax_y.setMinorGridLineVisible(False)
        self.ax_y.setGridLineColor(QColor("#E5E7EB"))
        self.ax_y.setLabelsColor(QColor("#6B7280"))
        self.ax_y.setLinePenColor(QColor("#E5E7EB"))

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

        self.lbl_title = QLabel(title)
        self.lbl_title.setStyleSheet("color:#111827; font-weight:700; font-size: 11px;")
        root.addWidget(self.lbl_title)

        self.view.setMinimumHeight(90)
        root.addWidget(self.view)

    def set_title(self, title: str):
        self.lbl_title.setText(title)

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
    def __init__(self, i18n: I18n, student_name: str = "Student #5"):
        super().__init__()
        self.i18n = i18n
        self.student_name = student_name
        self.state = LiveState()
        self._state_key = "insights.stable"
        self._insight_key = "insight.stable_text"
        self._alert_key = "alert.none"
        self._last_att = 0.0
        self._last_dr = 0.0

        self.att_hist: Deque[float] = deque(maxlen=120)
        self.wl_hist: Deque[float] = deque(maxlen=120)
        self.dr_hist: Deque[float] = deque(maxlen=120)

        self._build_ui()

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(1000)

        self.i18n.language_changed.connect(self._apply_texts)
        self._apply_texts()

    def _build_ui(self):
        # ✅ Light theme like reference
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

        # Header (gradient)
        header = QFrame()
        header.setMinimumHeight(120)
        header.setStyleSheet("""
            QFrame{
                border-radius: 18px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #9AA7FF, stop:0.55 #B58BFF, stop:1 #F5A3C7);
            }
            QLabel{ color: white; }
        """)
        shadow(header, blur=20, y=6)

        hl = QHBoxLayout(header)
        hl.setContentsMargins(20, 18, 20, 18)
        hl.setSpacing(12)

        self.lbl_icon = QLabel("🧠")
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
        self.lbl_title.setFont(QFont("Segoe UI", 28, QFont.Bold))
        self.lbl_subtitle = QLabel()
        self.lbl_subtitle.setStyleSheet("color: rgba(255,255,255,0.88);")
        self.lbl_subtitle.setFont(QFont("Segoe UI", 10))
        header_text.addWidget(self.lbl_title)
        header_text.addWidget(self.lbl_subtitle)
        hl.addLayout(header_text)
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
        info_block = card(bg="#FFFFFF", radius=16, border="1px solid rgba(0,0,0,0.06)")
        info_block.setFixedWidth(360)
        ib = QVBoxLayout(info_block)
        ib.setContentsMargins(12, 12, 12, 12)
        ib.setSpacing(12)

        # Row with 2 mini cards
        row = QHBoxLayout()
        row.setSpacing(10)
        ib.addLayout(row)

        mini1 = QFrame()
        mini1.setStyleSheet("""
            QFrame{ background:#FFFFFF; border:1px solid rgba(0,0,0,0.06); border-radius:12px; }
            QLabel{ color:#111827; }
        """)
        m1 = QVBoxLayout(mini1)
        m1.setContentsMargins(12, 10, 12, 10)
        m1.setSpacing(6)

        self.lbl_name = QLabel()
        self.lbl_name.setFont(QFont("Segoe UI", 11, QFont.Bold))
        m1.addWidget(self.lbl_name)

        self.lbl_role = QLabel()
        self.lbl_role.setStyleSheet("color:#6B7280; font-size: 10px;")
        m1.addWidget(self.lbl_role)

        self.lbl_sess = QLabel()
        self.lbl_sess.setStyleSheet("color:#6B7280; font-size: 10px;")
        m1.addWidget(self.lbl_sess)

        row.addWidget(mini1, 1)

        mini2 = QFrame()
        mini2.setStyleSheet("""
            QFrame{ background:#FFFFFF; border:1px solid rgba(0,0,0,0.06); border-radius:12px; }
        """)
        m2 = QVBoxLayout(mini2)
        m2.setContentsMargins(12, 10, 12, 10)
        m2.setSpacing(8)

        self.lbl_conn = QLabel()
        self.lbl_conn.setStyleSheet("color:#DC2626; font-weight:900;")
        m2.addWidget(self.lbl_conn)

        self.lbl_updates = QLabel()
        self.lbl_updates.setStyleSheet("color:#6B7280; font-size: 10px;")
        m2.addWidget(self.lbl_updates)

        row.addWidget(mini2, 1)

        top.addWidget(info_block)

        # Gauges (3 cards)
        g_row = QHBoxLayout()
        g_row.setSpacing(12)

        g1_card, self.g_att, self.lbl_g_att = gauge_card("Attention", QColor("#22C55E"))
        g2_card, self.g_wl, self.lbl_g_wl = gauge_card("Workload", QColor("#3B82F6"))
        g3_card, self.g_dr, self.lbl_g_dr = gauge_card("Drowsiness", QColor("#EF4444"))

        g_row.addWidget(g1_card)
        g_row.addWidget(g2_card)
        g_row.addWidget(g3_card)

        top.addLayout(g_row, 1)

        # --- Trends big card (no mini cards) ---
        trends = card(bg="#FFFFFF", radius=16, border="1px solid rgba(0,0,0,0.06)")
        tl = QVBoxLayout(trends)
        tl.setContentsMargins(16, 14, 16, 14)
        tl.setSpacing(10)

        self.lbl_trends = QLabel()
        self.lbl_trends.setFont(QFont("Segoe UI", 11, QFont.Bold))
        self.lbl_trends.setStyleSheet("color:#111827;")
        tl.addWidget(self.lbl_trends)

        self.ch_att = TrendChart("")
        self.ch_wl = TrendChart("")
        self.ch_dr = TrendChart("")

        tl.addWidget(self.ch_att)
        tl.addWidget(self.ch_wl)
        tl.addWidget(self.ch_dr)

        left.addWidget(trends, 1)

        # --- Right: Insights card ---
        rec = card(bg="#FFFFFF", radius=16, border="1px solid rgba(0,0,0,0.06)")
        rl = QVBoxLayout(rec)
        rl.setContentsMargins(16, 14, 16, 14)
        rl.setSpacing(10)

        head = QHBoxLayout()
        head.setSpacing(10)

        self.lbl_rec_icon = QLabel("🚨")
        self.lbl_rec_icon.setFixedWidth(22)
        self.lbl_rec_icon.setAlignment(Qt.AlignCenter)
        head.addWidget(self.lbl_rec_icon)

        self.lbl_rec_title = QLabel()
        self.lbl_rec_title.setFont(QFont("Segoe UI", 11, QFont.Bold))
        self.lbl_rec_title.setStyleSheet("color:#111827;")
        head.addWidget(self.lbl_rec_title)

        head.addStretch(1)

        self.lbl_state = QLabel()
        self.lbl_state.setStyleSheet("color:#EF4444; font-weight:800; font-size: 10px;")
        head.addWidget(self.lbl_state)

        rl.addLayout(head)

        self.rec_box = QTextEdit()
        self.rec_box.setReadOnly(True)
        self.rec_box.setStyleSheet("""
            QTextEdit{
                background: #F5F3FF;
                border: 1px solid rgba(99,102,241,0.18);
                border-radius: 14px;
                padding: 10px;
                color: #111827;
                font-size: 10px;
            }
        """)
        self.rec_box.setText("")
        rl.addWidget(self.rec_box, 1)

        right.addWidget(rec, 1)

        # --- Bottom warning bar ---
        self.alert = QFrame()
        self.alert.setStyleSheet("""
            QFrame{
                background: #FBEFD4;
                border: 1px solid rgba(245,158,11,0.25);
                border-radius: 12px;
            }
            QLabel{ color:#D97706; font-weight:800; }
        """)
        al = QHBoxLayout(self.alert)
        al.setContentsMargins(12, 8, 12, 8)
        self.lbl_alert_icon = QLabel("⚠️")
        self.lbl_alert_icon.setFixedWidth(22)
        al.addWidget(self.lbl_alert_icon)
        self.lbl_alert = QLabel()
        al.addWidget(self.lbl_alert)
        root.addWidget(self.alert)

    # ---------------- API from main.py ----------------
    def set_connected(self, ok: bool):
        self.state.connected = bool(ok)
        if ok:
            self.lbl_conn.setText(f"🔗 {self.i18n.tr('status.connected')}")
            self.lbl_conn.setStyleSheet("color:#16A34A; font-weight:900;")
        else:
            self.lbl_conn.setText(f"🔗 {self.i18n.tr('status.disconnected')}")
            self.lbl_conn.setStyleSheet("color:#DC2626; font-weight:900;")

    def update_from_met(self, met_list: list):
        if not isinstance(met_list, (list, tuple)) or len(met_list) < 13:
            return

        attention = float(met_list[1]) if met_list[0] else 0.0
        eng = float(met_list[3]) if met_list[2] else 0.0
        rel = float(met_list[9]) if met_list[8] else 0.0

        workload = eng
        drowsy = rel
        self._last_att = attention
        self._last_dr = drowsy

        # gauges
        self.g_att.set_value(attention)
        self.g_wl.set_value(workload)
        self.g_dr.set_value(drowsy)

        # history
        self.att_hist.append(attention * 100.0)
        self.wl_hist.append(workload * 100.0)
        self.dr_hist.append(drowsy * 100.0)

        self.state.updates += 1
        self.lbl_updates.setText(f"• {self.i18n.tr('updates', n=self.state.updates)}")

        # charts
        self.ch_att.set_points(list(self.att_hist)[-60:])
        self.ch_wl.set_points(list(self.wl_hist)[-60:])
        self.ch_dr.set_points(list(self.dr_hist)[-60:])

        self._insights(attention, workload, drowsy)

    # ---------------- internals ----------------
    def _tick(self):
        if self.state.connected:
            self.state.seconds += 1
        self.lbl_sess.setText(self.i18n.tr("session", sec=self.state.seconds))

    def _insights(self, att: float, wl: float, dr: float):
        attp = int(att * 100)
        drp = int(dr * 100)

        if attp <= 25:
            self._state_key = "insights.needs_attention"
            self._insight_key = "insight.low_attention"
            self._alert_key = "alert.attention_drop"
            self.lbl_state.setText(self.i18n.tr(self._state_key))
            self.rec_box.setText(self.i18n.tr(self._insight_key, att=attp))
            self.lbl_alert.setText(self.i18n.tr(self._alert_key))
        elif drp >= 70:
            self._state_key = "insights.needs_attention"
            self._insight_key = "insight.high_drowsy"
            self._alert_key = "alert.drowsy_high"
            self.lbl_state.setText(self.i18n.tr(self._state_key))
            self.rec_box.setText(self.i18n.tr(self._insight_key, dr=drp))
            self.lbl_alert.setText(self.i18n.tr(self._alert_key))
        else:
            self._state_key = "insights.stable"
            self._insight_key = "insight.stable_text"
            self._alert_key = "alert.none"
            self.lbl_state.setText(self.i18n.tr(self._state_key))
            self.rec_box.setText(self.i18n.tr(self._insight_key))
            self.lbl_alert.setText(self.i18n.tr(self._alert_key))

    def _apply_texts(self):
        self.lbl_title.setText(self.i18n.tr("dash.title"))
        self.lbl_subtitle.setText(self.i18n.tr("dash.subtitle", student=self.student_name))
        self.lbl_name.setText(self.i18n.tr("dash.learner", student=self.student_name))
        self.lbl_role.setText(self.i18n.tr("dash.role", role=self.i18n.tr("role.student")))
        self.lbl_sess.setText(self.i18n.tr("session", sec=self.state.seconds))
        self.lbl_conn.setText(
            f"🔗 {self.i18n.tr('status.connected')}"
            if self.state.connected
            else f"🔗 {self.i18n.tr('status.disconnected')}"
        )
        self.lbl_updates.setText(f"• {self.i18n.tr('updates', n=self.state.updates)}")
        self.lbl_trends.setText(self.i18n.tr("dash.trends"))
        self.lbl_rec_title.setText(self.i18n.tr("insights.title"))
        self.lbl_state.setText(self.i18n.tr(self._state_key))
        if self._insight_key == "insight.low_attention":
            self.rec_box.setText(self.i18n.tr(self._insight_key, att=int(self._last_att * 100)))
        elif self._insight_key == "insight.high_drowsy":
            self.rec_box.setText(self.i18n.tr(self._insight_key, dr=int(self._last_dr * 100)))
        else:
            self.rec_box.setText(self.i18n.tr(self._insight_key))
        self.lbl_alert.setText(self.i18n.tr(self._alert_key))
        self.lbl_g_att.setText(self.i18n.tr("metric.attention").upper())
        self.lbl_g_wl.setText(self.i18n.tr("metric.workload").upper())
        self.lbl_g_dr.setText(self.i18n.tr("metric.drowsiness").upper())
        self.ch_att.set_title(self.i18n.tr("metric.attention"))
        self.ch_wl.set_title(self.i18n.tr("metric.workload"))
        self.ch_dr.set_title(self.i18n.tr("metric.drowsiness"))
        if not self.rec_box.toPlainText():
            self.rec_box.setText(self.i18n.tr("insight.stable_text"))
