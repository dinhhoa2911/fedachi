"""Cancellable work off the GUI thread. Never create QPixmap here."""
from threading import Event
from PySide6.QtCore import QThread, Signal


class Job(QThread):
    succeeded = Signal(object)
    failed = Signal(str)
    progress = Signal(int)

    def __init__(self, function, parent=None):
        super().__init__(parent)
        self.function = function
        self.cancel_event = Event()

    def cancel(self):
        self.cancel_event.set()

    def run(self):
        try:
            self.succeeded.emit(self.function(self.cancel_event, self.progress.emit))
        except Exception as error:
            # Report failures to the GUI; do not strand its busy state or thread.
            self.failed.emit(str(error))
