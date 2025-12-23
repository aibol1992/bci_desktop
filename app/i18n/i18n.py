from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any

from PySide6.QtCore import QObject, Signal

from .translations import TRANSLATIONS


@dataclass
class I18nState:
    lang: str = "en"  # default


class I18n(QObject):
    language_changed = Signal(str)

    def __init__(self, default_lang: str = "en"):
        super().__init__()
        self.state = I18nState(lang=default_lang if default_lang in TRANSLATIONS else "en")

    def set_lang(self, lang: str):
        if lang in TRANSLATIONS and lang != self.state.lang:
            self.state.lang = lang
            self.language_changed.emit(lang)

    def tr(self, key: str, **kwargs) -> str:
        table: Dict[str, str] = TRANSLATIONS.get(self.state.lang, {})
        s = table.get(key)

        # fallback: EN → key
        if s is None:
            s = TRANSLATIONS.get("en", {}).get(key, key)

        if kwargs:
            try:
                return s.format(**kwargs)
            except Exception:
                return s
        return s
