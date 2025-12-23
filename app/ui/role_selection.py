from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QHBoxLayout, QPushButton,
    QFrame, QMessageBox, QSizePolicy
)

from app.i18n.i18n import I18n

# ---------- Card widget ----------
class SelectCard(QFrame):
    clicked = Signal(str)

    def __init__(self, key: str, title: str, subtitle: str = ""):
        super().__init__()
        self.key = key
        self.title = title
        self.subtitle = subtitle
        self._selected = False

        self.setObjectName("card")
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedSize(320, 180)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(10)
        layout.setAlignment(Qt.AlignCenter)

        self.lbl_title = QLabel(title)
        self.lbl_title.setAlignment(Qt.AlignCenter)
        self.lbl_title.setObjectName("cardTitle")

        self.lbl_sub = QLabel(subtitle)
        self.lbl_sub.setAlignment(Qt.AlignCenter)
        self.lbl_sub.setObjectName("cardSub")

        layout.addWidget(self.lbl_title)
        layout.addWidget(self.lbl_sub)
        self.lbl_sub.setVisible(bool(subtitle))

        self.apply_style()

    def mousePressEvent(self, event):
        self.clicked.emit(self.key)

    def set_selected(self, sel: bool):
        self._selected = sel
        self.apply_style()

    def apply_style(self):
        if self._selected:
            self.setProperty("selected", True)
        else:
            self.setProperty("selected", False)
        # refresh stylesheet
        self.style().unpolish(self)
        self.style().polish(self)

    def set_text(self, title: str, subtitle: str = ""):
        self.title = title
        self.subtitle = subtitle
        self.lbl_title.setText(title)
        self.lbl_sub.setText(subtitle)
        self.lbl_sub.setVisible(bool(subtitle))


# ---------- Screen ----------
class RoleSelectionScreen(QWidget):
    proceed = Signal(dict)  # emits {"source":..., "role":...}

    def __init__(self, i18n: I18n):
        super().__init__()
        self.i18n = i18n
        self.selected_source = None
        self.selected_role = None

        # Root layout = only container, no stylesheet chaos
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)

        # Main panel with gradient background
        panel = QFrame()
        panel.setObjectName("panel")
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(40, 26, 40, 26)
        panel_layout.setSpacing(18)
        root.addWidget(panel)

        # Top header frame (title)
        header = QFrame()
        header.setObjectName("header")
        header_l = QVBoxLayout(header)
        header_l.setContentsMargins(18, 14, 18, 14)
        header_l.setSpacing(6)

        self.lbl_title = QLabel()
        self.lbl_title.setAlignment(Qt.AlignCenter)
        self.lbl_title.setObjectName("mainTitle")

        self.lbl_subtitle = QLabel()
        self.lbl_subtitle.setAlignment(Qt.AlignCenter)
        self.lbl_subtitle.setObjectName("mainSubTitle")

        header_l.addWidget(self.lbl_title)
        header_l.addWidget(self.lbl_subtitle)

        lang_row = QHBoxLayout()
        lang_row.setSpacing(8)
        lang_row.setAlignment(Qt.AlignRight)

        self.lbl_lang = QLabel()
        self.lbl_lang.setObjectName("langLabel")
        lang_row.addWidget(self.lbl_lang)

        self.btn_lang_kz = QPushButton("KZ")
        self.btn_lang_kz.setObjectName("langBtn")
        self.btn_lang_ru = QPushButton("RU")
        self.btn_lang_ru.setObjectName("langBtn")
        self.btn_lang_en = QPushButton("EN")
        self.btn_lang_en.setObjectName("langBtn")
        lang_row.addWidget(self.btn_lang_kz)
        lang_row.addWidget(self.btn_lang_ru)
        lang_row.addWidget(self.btn_lang_en)

        header_l.addLayout(lang_row)
        panel_layout.addWidget(header)

        # Cards area container
        cards_wrap = QFrame()
        cards_wrap.setObjectName("cardsWrap")
        cards_l = QVBoxLayout(cards_wrap)
        cards_l.setContentsMargins(0, 0, 0, 0)
        cards_l.setSpacing(18)
        panel_layout.addWidget(cards_wrap, 1)

        # Source cards row
        row1 = QHBoxLayout()
        row1.setSpacing(18)
        row1.setAlignment(Qt.AlignCenter)

        self.card_headset = SelectCard("headset", "", "")
        self.card_dataset = SelectCard("dataset", "", "")

        self.card_headset.clicked.connect(self._on_select_source)
        self.card_dataset.clicked.connect(self._on_select_source)

        row1.addWidget(self.card_headset)
        row1.addWidget(self.card_dataset)
        cards_l.addLayout(row1)

        # Role cards row
        row2 = QHBoxLayout()
        row2.setSpacing(18)
        row2.setAlignment(Qt.AlignCenter)

        self.card_student = SelectCard("student", "", "")
        self.card_teacher = SelectCard("teacher", "", "")

        self.card_student.clicked.connect(self._on_select_role)
        self.card_teacher.clicked.connect(self._on_select_role)

        row2.addWidget(self.card_student)
        row2.addWidget(self.card_teacher)
        cards_l.addLayout(row2)

        # Bottom hint frame
        footer = QFrame()
        footer.setObjectName("footer")
        footer_l = QVBoxLayout(footer)
        footer_l.setContentsMargins(18, 10, 18, 10)

        self.hint = QLabel()
        self.hint.setAlignment(Qt.AlignCenter)
        self.hint.setObjectName("hintText")
        footer_l.addWidget(self.hint)

        panel_layout.addWidget(footer)

        # Continue button
        self.btn = QPushButton()
        self.btn.setObjectName("continueBtn")
        self.btn.setFixedWidth(180)
        self.btn.setFixedHeight(46)
        self.btn.setEnabled(False)
        self.btn.clicked.connect(self._proceed)
        panel_layout.addWidget(self.btn, alignment=Qt.AlignCenter)

        # Apply global stylesheet (stable)
        self.setStyleSheet("""
        /* Whole screen */
        QWidget { font-family: Segoe UI; }

        QFrame#panel {
            background: #0F1116;   /* Dark outer */
        }

        QFrame#header {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 #6A5CFF, stop:1 #F3A6C8);
            border-radius: 14px;
        }

        QLabel#mainTitle {
            color: white;
            font-size: 34px;
            font-weight: 900;
        }

        QLabel#mainSubTitle {
            color: rgba(255,255,255,0.88);
            font-size: 14px;
        }

        QLabel#langLabel {
            color: rgba(255,255,255,0.92);
            font-size: 12px;
            font-weight: 700;
        }

        QPushButton#langBtn {
            background: rgba(255,255,255,0.18);
            color: white;
            border: none;
            border-radius: 10px;
            padding: 4px 8px;
            font-size: 11px;
            font-weight: 700;
        }
        QPushButton#langBtn:hover {
            background: rgba(255,255,255,0.28);
        }

        QFrame#cardsWrap {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                        stop:0 #8B7CFF, stop:1 #F3A6C8);
            border-radius: 18px;
            padding: 18px;
        }

        QFrame#footer {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 #8B7CFF, stop:1 #F3A6C8);
            border-radius: 14px;
        }

        QLabel#hintText {
            color: rgba(0,0,0,0.70);
            font-size: 13px;
            font-weight: 600;
        }

        /* Card styles */
        QFrame#card {
            background: rgba(255,255,255,0.96);
            border: 2px solid rgba(0,0,0,0.08);
            border-radius: 18px;
        }

        QFrame#card[selected="true"] {
            border: 3px solid #5B6CFF;
            background: rgba(255,255,255,1.0);
        }

        QLabel#cardTitle {
            color: #111827;
            font-size: 22px;
            font-weight: 900;
        }

        QLabel#cardSub {
            color: #6B7280;
            font-size: 12px;
        }

        QPushButton#continueBtn {
            background: #5B6CFF;
            color: white;
            border: none;
            border-radius: 14px;
            font-size: 16px;
            font-weight: 800;
            padding: 10px 18px;
        }
        QPushButton#continueBtn:disabled {
            background: rgba(91,108,255,0.45);
            color: rgba(255,255,255,0.90);
        }
        QPushButton#continueBtn:hover:!disabled {
            background: #4457FF;
        }
        """)

        self.btn_lang_kz.clicked.connect(lambda: self.i18n.set_lang("kz"))
        self.btn_lang_ru.clicked.connect(lambda: self.i18n.set_lang("ru"))
        self.btn_lang_en.clicked.connect(lambda: self.i18n.set_lang("en"))
        self.i18n.language_changed.connect(self._apply_texts)
        self._apply_texts()

    def _on_select_source(self, key: str):
        self.selected_source = key
        self.card_headset.set_selected(key == "headset")
        self.card_dataset.set_selected(key == "dataset")
        self._refresh()

    def _on_select_role(self, key: str):
        self.selected_role = key
        self.card_student.set_selected(key == "student")
        self.card_teacher.set_selected(key == "teacher")
        self._refresh()

    def _refresh(self):
        ok = bool(self.selected_source and self.selected_role)
        self.btn.setEnabled(ok)

    def _proceed(self):
        if not (self.selected_source and self.selected_role):
            QMessageBox.warning(
                self,
                self.i18n.tr("warning.missing_selection.title"),
                self.i18n.tr("warning.missing_selection.body"),
            )
            return
        self.proceed.emit({"source": self.selected_source, "role": self.selected_role})

    def _apply_texts(self):
        self.lbl_lang.setText(self.i18n.tr("lang.label"))
        self.card_headset.set_text(
            self.i18n.tr("source.headset"),
            self.i18n.tr("source.headset.subtitle"),
        )
        self.card_dataset.set_text(
            self.i18n.tr("source.dataset"),
            self.i18n.tr("source.dataset.subtitle"),
        )
        self.card_student.set_text(
            self.i18n.tr("role.student"),
            self.i18n.tr("role.student.subtitle"),
        )
        self.card_teacher.set_text(
            self.i18n.tr("role.teacher"),
            self.i18n.tr("role.teacher.subtitle"),
        )
        self.hint.setText(self.i18n.tr("hint.select_both"))
        self.btn.setText(self.i18n.tr("btn.continue"))
        self.lbl_title.setText(self.i18n.tr("role_selection.title"))
        self.lbl_subtitle.setText(self.i18n.tr("role_selection.subtitle"))
