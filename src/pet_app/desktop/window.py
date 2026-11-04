import time
import sys
from pathlib import Path
from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QIcon, QPainter, QPixmap, QRegion
from PySide6.QtWidgets import QApplication, QMenu, QMessageBox, QSystemTrayIcon, QWidget
from pet_app.domain.behavior import Behavior, State
from pet_app.desktop.animation_player import AnimationPlayer
from pet_app.packages.library import Library

SAMPLE_PET = Path(__file__).resolve().parents[1] / "assets/sample-cat"


class PetWindow(QWidget):
    def __init__(self, settings, settings_path, pet_directory=None, library=None):
        super().__init__()
        self.settings, self.settings_path = settings, settings_path
        self.library = library or Library(settings_path.parent / "library")
        self.library.cleanup_staging()
        self.library_dialog = None
        self._closing = False
        self._pending_delete = None
        self.behavior = Behavior()
        self.player = AnimationPlayer()
        self.active_pet_id = None
        if pet_directory is not None:
            self.player.load(pet_directory)  # Session-only override; preserve saved library ID.
        else:
            entry = self.library.get(settings.selected_pet_id)
            if entry is not None and self.player.load(entry.root):
                self.active_pet_id = entry.pet_id
            elif self.player.load(SAMPLE_PET):
                self.active_pet_id = "sample-cat"
            settings.selected_pet_id = self.active_pet_id or "sample-cat"
        self.drag_offset = None
        self.started = self.last_tick = time.monotonic()
        self.walk_remainder = 0.0
        self._resize_anchor = self._resize_position = None
        self.setWindowTitle("Itachi Desktop Pet")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool | Qt.WindowType.WindowDoesNotAcceptFocus)
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, settings.on_top)
        self.setFixedSize(settings.size, settings.size)
        self.move(settings.x, settings.y)
        self.keep_on_screen()
        self.menu = QMenu()
        for label, state in (("Đứng", State.IDLE), ("Đi", State.WALK), ("Ngủ", State.SLEEP)):
            self.menu.addAction(label, lambda checked=False, s=state: self.behavior.set_state(s))
        auto = self.menu.addAction("Tự đổi hành động")
        auto.setCheckable(True)
        auto.setChecked(True)
        auto.toggled.connect(lambda enabled: setattr(self.behavior, "automatic", enabled))
        top = self.menu.addAction("Luôn nổi")
        top.setCheckable(True)
        top.setChecked(settings.on_top)
        top.toggled.connect(self.toggle_top)
        sizes = self.menu.addMenu("Kích thước")
        for size in (120, 180, 240):
            sizes.addAction(str(size), lambda checked=False, s=size: self.change_size(s))
        self.menu.addSeparator()
        self.import_action = self.menu.addAction("Nhập .petpack…", self.choose_package)
        self.menu.addAction("Thư viện thú cưng…", self.show_library)
        self.menu.addSeparator()
        self.menu.addAction("Đưa thú cưng về màn hình chính", self.reset_position)
        self.menu.addAction("Thoát", self.close)
        self.tray = QSystemTrayIcon(self.pet_icon(), self)
        self.tray.setToolTip("Itachi • Nhấp phải để điều khiển")
        self.tray.setContextMenu(self.menu)
        if QSystemTrayIcon.isSystemTrayAvailable():
            self.tray.show()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(33)
        QApplication.instance().aboutToQuit.connect(self.save_settings)

    def pet_icon(self):
        image = self.player.preview_pixmap()
        if image is None:
            image = QPixmap(180, 180)
            image.fill(Qt.GlobalColor.transparent)
            painter = QPainter(image)
            self.player.paint(painter, 180, State.IDLE, 0, 1)
            painter.end()
        return QIcon(image)

    def library_ui(self):
        if self.library_dialog is None:
            from pet_app.desktop.library_dialog import LibraryDialog
            self.library_dialog = LibraryDialog(self.library, self)
            self.library_dialog.busyChanged.connect(self._library_busy_changed)
            self.library_dialog.activateRequested.connect(self.activate_pet)
            self.library_dialog.deleteRequested.connect(self.delete_pet)
            self.library_dialog.active_id = self.active_pet_id
            self.library_dialog.refresh(self.active_pet_id)
        return self.library_dialog

    def show_library(self):
        self.library_ui()
        if not self.library_dialog.busy:
            self.library_dialog.refresh()
        self.library_dialog.show()
        self.library_dialog.raise_()
        self.library_dialog.activateWindow()
        return self.library_dialog

    def activate_pet(self, pet_id, after=None):
        panel = self.library_ui()
        if self._closing or panel.busy:
            return False
        entry = self.library.get(pet_id)
        if entry is None:
            panel.status.setText("Không tìm thấy gói hợp lệ trong thư viện.")
            return False
        from pet_app.packages.images import prepare_pet
        def ready(prepared):
            if self._closing:
                return
            old = self.player.geometry(self.width())
            anchor = self.x() + old.anchor_x, self.y() + old.anchor_y
            self.player.adopt(prepared)
            new = self.player.geometry(self.width())
            self.move(round(anchor[0] - new.anchor_x), round(anchor[1] - new.anchor_y))
            self.keep_on_screen()
            self._resize_anchor = self._resize_position = None
            self.behavior.set_state(State.IDLE)
            self.active_pet_id = entry.pet_id
            self.settings.selected_pet_id = entry.pet_id
            saved = self.save_settings()
            self.tray.setIcon(self.pet_icon())
            panel.active_id = entry.pet_id
            panel.refresh(entry.pet_id)
            panel.status.setText(f"Đang dùng {entry.name}." if saved else
                                 "Đã đổi thú cưng nhưng không lưu được cài đặt; kiểm tra quyền ghi.")
            self.update()
            if after:
                after()
        return panel.run_job(lambda cancel, progress: prepare_pet(entry.root, cancel, progress),
                             ready, f"Đang nạp {entry.name}…")

    def choose_package(self):
        self.show_library().choose_file()

    def _library_busy_changed(self, busy):
        self.import_action.setEnabled(not busy)
        if not busy and self._closing:
            self._pending_delete = None
            QTimer.singleShot(0, self.close)
        elif not busy and self._pending_delete:
            pet_id, self._pending_delete = self._pending_delete, None
            self._start_delete(pet_id)

    def confirm_delete(self, entry):
        box = QMessageBox(self.library_ui())
        box.setWindowTitle("Xóa thú cưng")
        box.setIcon(QMessageBox.Icon.Question)
        box.setTextFormat(Qt.TextFormat.PlainText)
        box.setText(f"Xóa {entry.name} khỏi thư viện trên máy?")
        box.setInformativeText("Có thể nhập lại từ file .petpack gốc. Mẫu đi kèm luôn được giữ.")
        box.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        box.setDefaultButton(QMessageBox.StandardButton.No)
        return box.exec() == QMessageBox.StandardButton.Yes

    def delete_pet(self, pet_id):
        panel = self.library_ui()
        if self._closing or panel.busy:
            return False
        entry = self.library.get(pet_id)
        if entry is None or entry.bundled:
            panel.status.setText("Chỉ xóa được gói đã nhập hợp lệ; mẫu đi kèm được bảo vệ.")
            return False
        if not self.confirm_delete(entry):
            return False
        active = (self.active_pet_id == entry.pet_id or
                  (self.player.manifest and self.player.manifest.root == entry.root))
        if active:
            preserved = (self.settings.selected_pet_id if self.active_pet_id is None
                         and self.settings.selected_pet_id.casefold() != entry.pet_id.casefold() else None)
            def queued():
                if preserved:
                    self.settings.selected_pet_id = preserved
                    self.save_settings()
                self._pending_delete = entry.pet_id
            return self.activate_pet("sample-cat", after=queued)
        return self._start_delete(entry.pet_id)

    def _start_delete(self, pet_id):
        panel = self.library_ui()
        def removed(warning):
            saved = True
            if self.settings.selected_pet_id.casefold() == pet_id.casefold():
                self.settings.selected_pet_id = "sample-cat"
                saved = self.save_settings()
            panel.refresh()
            message = warning or "Đã xóa gói khỏi thư viện."
            if not saved:
                message += " Không lưu được cài đặt; lần mở lại sẽ kiểm tra lựa chọn cũ."
            panel.status.setText(message)
        return panel.run_job(lambda cancel, progress: self.library.delete(pet_id, cancel),
                             removed, "Đang xóa gói…")

    def keep_on_screen(self):
        center = self.frameGeometry().center()
        screen = QApplication.screenAt(center) or QApplication.primaryScreen()
        area = screen.availableGeometry()
        self.move(max(area.left(), min(self.x(), area.right() - self.width() + 1)),
                  max(area.top(), min(self.y(), area.bottom() - self.height() + 1)))

    def reset_position(self):
        area = QApplication.primaryScreen().availableGeometry()
        self.move(area.right() - self.width() - 30, area.bottom() - self.height())

    def toggle_top(self, enabled):
        self.settings.on_top = enabled
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, enabled)
        self.show()

    def change_size(self, size):
        old_anchor = self.player.geometry(self.width())
        # Retain the exact target across resizes; integer window coordinates
        # otherwise accumulate rounding drift. Walking/dragging starts a new target.
        global_anchor = (self._resize_anchor if self._resize_position == self.pos()
                         else (self.x() + old_anchor.anchor_x, self.y() + old_anchor.anchor_y))
        self.setFixedSize(size, size)
        new_anchor = self.player.geometry(size)
        self.move(round(global_anchor[0] - new_anchor.anchor_x),
                  round(global_anchor[1] - new_anchor.anchor_y))
        requested = self.pos()
        self.keep_on_screen()
        self._resize_position = self.pos()
        self._resize_anchor = (global_anchor if requested == self.pos()
                               else (self.x() + new_anchor.anchor_x, self.y() + new_anchor.anchor_y))

    def tick(self):
        now = time.monotonic()
        dt = min(now - self.last_tick, .1)
        self.last_tick = now
        self.behavior.tick(dt)
        if self.behavior.state == State.WALK and self.drag_offset is None:
            self.walk_remainder += 45 * dt * self.behavior.direction
            step = int(self.walk_remainder)
            self.walk_remainder -= step
            previous = self.x()
            self.move(self.x() + step, self.y())
            self.keep_on_screen()
            if step and self.x() == previous:
                self.behavior.direction *= -1
        self.update()

    def paintEvent(self, event):
        image = QPixmap(self.size())
        image.fill(Qt.GlobalColor.transparent)
        p = QPainter(image)
        self.player.paint(p, self.width(), self.behavior.state,
                          time.monotonic() - self.started, self.behavior.direction)
        p.end()
        # Native window mask lets transparent pixels pass mouse events through.
        self.setMask(QRegion(image.mask()))
        painter = QPainter(self)
        painter.drawPixmap(0, 0, image)
        painter.end()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_offset = event.globalPosition().toPoint() - self.pos()
            self.behavior.set_state(State.DRAG)

    def mouseMoveEvent(self, event):
        if self.drag_offset is not None:
            self.move(event.globalPosition().toPoint() - self.drag_offset)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.drag_offset is not None:
            self.drag_offset = None
            self.keep_on_screen()
            self.behavior.set_state(State.IDLE)

    def contextMenuEvent(self, event):
        self.menu.popup(event.globalPos())

    def save_settings(self):
        self.settings.x, self.settings.y = self.x(), self.y()
        self.settings.size = self.width()
        try:
            self.settings.save(self.settings_path)
            return True
        except OSError as error:
            print(f"Không lưu được cài đặt: {error}", file=sys.stderr)
            return False

    def closeEvent(self, event):
        if self.library_dialog and self.library_dialog.busy:
            self._closing = True
            self.library_dialog.cancel_pending()
            event.ignore()
            return
        self.timer.stop()
        self.tray.hide()
        if self.library_dialog:
            self.library_dialog.hide()
        self.player.clear()
        QApplication.instance().quit()
        event.accept()
