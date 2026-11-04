"""Original code-drawn cat, retained as the last-resort offline fallback."""
import math
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPen, QPolygonF
from pet_app.domain.behavior import State


def paint_pet(p: QPainter, size: int, state: State, elapsed: float, direction: int):
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.scale(size / 180, size / 180)
    if direction < 0:
        p.translate(180, 0)
        p.scale(-1, 1)
    bob = math.sin(elapsed * (10 if state == State.WALK else 3)) * 2
    p.translate(0, bob)
    p.setPen(QPen(QColor("#583d32"), 3))
    p.setBrush(QColor("#e9b779"))
    p.drawEllipse(QRectF(44, 83, 95, 63))
    p.drawEllipse(QRectF(129, 84, 20, 52))
    for x, phase in ((57, 0), (106, math.pi)):
        step = math.sin(elapsed * 10 + phase) * 5 if state == State.WALK else 0
        p.drawRoundedRect(QRectF(x + step, 128, 23, 24), 9, 9)
    p.drawPolygon(QPolygonF([QPointF(40, 68), QPointF(43, 28), QPointF(74, 48)]))
    p.drawPolygon(QPolygonF([QPointF(97, 48), QPointF(128, 28), QPointF(134, 76)]))
    p.drawEllipse(QRectF(34, 43, 106, 79))
    p.setPen(QPen(QColor("#583d32"), 4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    sleeping = state == State.SLEEP
    blink = elapsed % 5 > 4.8
    for x in (62, 108):
        if sleeping or blink:
            p.drawLine(QPointF(x - 5, 78), QPointF(x + 5, 78))
        else:
            p.drawPoint(QPointF(x, 77))
    p.setBrush(QColor("#b66f6b"))
    p.drawEllipse(QRectF(80, 85, 12, 8))
    p.drawLine(QPointF(86, 94), QPointF(80, 100))
    p.drawLine(QPointF(86, 94), QPointF(92, 100))
    if sleeping:
        p.drawText(QPointF(142, 42 - math.sin(elapsed * 2) * 4), "z Z")
