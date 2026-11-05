"""Cancellable work off the GUI thread. Never create QPixmap here."""
from threading import Event
from PySide6.QtCore import QThread, Signal
from pet_app.diagnostics import report_error
from pet_app.packages.archive import Cancelled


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
            if not isinstance(error, Cancelled):
                report_error("job_failed", error)
            self.failed.emit(str(error))
