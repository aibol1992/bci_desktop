from PySide6.QtCore import QObject, Signal


class EventBus(QObject):
    """
    Thread-safe Qt event bridge.
    Background threads call bus.post(type, payload).
    UI receives via sig_event on main thread.
    """
    sig_event = Signal(str, object)

    def post(self, event_type: str, payload=None):
        self.sig_event.emit(str(event_type), payload)
