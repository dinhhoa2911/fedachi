"""Preloaded PNG animation player with an offline code-rendered fallback."""
from pathlib import Path

from PySide6.QtCore import QPointF, QThread
from PySide6.QtGui import QGuiApplication, QPainter, QPixmap

from pet_app.desktop.code_renderer import paint_pet
from pet_app.domain.animation import Timeline, layout
from pet_app.packages.manifest import ManifestError
from pet_app.packages.images import prepare_pet
from pet_app.diagnostics import report_error


class AnimationPlayer:
    def __init__(self):
        self.manifest = None
        self.timeline = None
        self._frames = {}
        self.last_error = None
        self.generation = 0

    @property
    def using_png(self):
        return self.manifest is not None

    @property
    def cached_frame_count(self):
        return len(self._frames)

    def load(self, directory: str | Path) -> bool:
        """Atomically replace the active set; failed replacement preserves it."""
        try:
            return self.adopt(prepare_pet(directory))
        except (ManifestError, MemoryError) as error:
            self.last_error = str(error)
            report_error("pet_load_failed", error)
            return False

    def adopt(self, prepared):
        """Create pixmaps and swap atomically, on the GUI thread only."""
        app = QGuiApplication.instance()
        if app is None or QThread.currentThread() != app.thread():
            raise ManifestError("Chỉ được kích hoạt pixmap trên GUI thread.")
        frames = {}
        for path, image in prepared.images.items():
            pixmap = QPixmap.fromImage(image)
            if pixmap.isNull():
                raise ManifestError(f"Cannot cache PNG: {path.name}")
            frames[path] = pixmap
        self.manifest, self._frames = prepared.manifest, frames
        self.timeline = Timeline(prepared.manifest)
        self.last_error = None
        self.generation += 1
        return True

    def preview_pixmap(self):
        return QPixmap(self._frames[self.manifest.preview]) if self.manifest else None

    def clear(self):
        self._frames.clear()
        self.manifest = self.timeline = None
        self.last_error = None
        self.generation += 1

    def frame_key(self, state, now, direction, size):
        if self.manifest:
            animation, index = self.timeline.select(state, now)
            return self.generation, state, animation.frames[index], direction, size
        return self.generation, state, int(max(0, now) * 30), direction, size

    def geometry(self, size):
        if self.manifest:
            animation = self.manifest.animations['idle']
            return layout(size, animation.size, animation.anchor)
        return layout(size, (180, 180), (90, 154))

    def paint(self, painter: QPainter, size: int, state: str, now: float, direction: int):
        if not self.manifest:
            painter.save()
            try:
                paint_pet(painter, size, state, now, direction)
            finally:
                painter.restore()
            return
        animation, index = self.timeline.select(state, now)
        geometry = self.geometry(size)
        painter.save()
        try:
            painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
            painter.translate(geometry.anchor_x, geometry.anchor_y)
            painter.scale(geometry.scale * (-1 if direction < 0 else 1), geometry.scale)
            painter.drawPixmap(QPointF(-animation.anchor[0], -animation.anchor[1]),
                               self._frames[animation.frames[index]])
        finally:
            painter.restore()
