from __future__ import annotations

from typing import List

from PySide6.QtCore import Qt, QRectF, QMargins
from PySide6.QtGui import QFont, QPainter, QPen, QColor
from PySide6.QtWidgets import QWidget, QLabel, QFrame, QVBoxLayout, QSizePolicy, QGraphicsDropShadowEffect
from PySide6.QtCharts import QChart, QChartView, QLineSeries, QValueAxis


def shadow(widget: QWidget, blur=18, y=5):
    fx = QGraphicsDropShadowEffect()
    fx.setBlurRadius(blur)
    fx.setOffset(0, y)
    fx.setColor(QColor(0, 0, 0, 35))
    widget.setGraphicsEffect(fx)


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
