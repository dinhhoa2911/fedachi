"""Decode a small set of Windows power/session messages without platform APIs."""


def session_event(message, value):
    if message == 0x0218:  # WM_POWERBROADCAST
        if value == 4:
            return "sleep"
        if value in (6, 7, 18):
            return "wake"
    if message == 0x02B1:  # WM_WTSSESSION_CHANGE
        return {7: "lock", 8: "unlock"}.get(value)
    return None
