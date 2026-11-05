"""Small rotating error log: event codes and exception types, never raw data."""
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
import sys

MAX_LOG_BYTES = 256 * 1024
BACKUPS = 2
EVENTS = frozenset({"pet_load_failed", "settings_save_failed", "job_failed", "staging_cleanup_failed",
                    "session_notifications_failed", "session_unregister_failed", "log_unavailable"})
LOGGER = logging.getLogger("pet_app.errors")
LOGGER.propagate = False
LOGGER.addHandler(logging.NullHandler())


class CodeFormatter(logging.Formatter):
    def format(self, record):
        event = getattr(record, "event_code", "unknown_event")
        error_type = getattr(record, "error_type", "UnknownError")
        if event not in EVENTS:
            event = "unknown_event"
        error_type = "".join(c for c in error_type if c.isascii() and c.isalnum())[:64] or "UnknownError"
        # Ignore record.msg, args, exc_info and stack_info, which might contain PII.
        return f"{self.formatTime(record)} {event} {error_type}"


def close_logging():
    for handler in LOGGER.handlers[:]:
        LOGGER.removeHandler(handler)
        handler.close()
    LOGGER.addHandler(logging.NullHandler())


def configure_logging(directory):
    close_logging()
    LOGGER.setLevel(logging.WARNING)
    formatter = CodeFormatter()
    try:
        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=True)
        handler = RotatingFileHandler(directory / "errors.log", maxBytes=MAX_LOG_BYTES,
                                      backupCount=BACKUPS, encoding="utf-8")
        handler.setFormatter(formatter)
        LOGGER.addHandler(handler)
        return directory / "errors.log"
    except OSError:
        # A read-only profile must not make the desktop app unusable.
        stream = logging.StreamHandler(sys.stderr)
        stream.setFormatter(formatter)
        LOGGER.addHandler(stream)
        report_error("log_unavailable", PermissionError())
        return None


def report_error(event, error):
    LOGGER.warning("", extra={"event_code": event, "error_type": type(error).__name__})
