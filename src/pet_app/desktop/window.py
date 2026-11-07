import time
import sys
from pathlib import Path
from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QIcon, QPainter, QPixmap, QRegion
from PySide6.QtWidgets import QApplication, QMenu, QMessageBox, QSystemTrayIcon, QWidget
from pet_app.domain.behavior import Behavior, State
from pet_app.domain.hamster_actions import Priority
from pet_app.domain.keyboard_buddy import KeyboardBuddy, STOP_DELAY
from pet_app.input.keyboard_activity import RawKeyboardActivity
from pet_app.domain.runtime import SessionClock
from pet_app.domain.screens import Box, place_window
from pet_app.domain.system_events import session_event
from pet_app.desktop.animation_player import AnimationPlayer
from pet_app.packages.library import Library
from pet_app.diagnostics import report_error

SAMPLE_PET = Path(__file__).resolve().parents[1] / "assets/sample-cat"


class PetWindow(QWidget):
    def __init__(self, settings, settings_path, pet_directory=None, library=None):
        super().__init__()
        self.settings, self.settings_path = settings, settings_path
        self.library = library or Library(settings_path.parent / "library")
        cleanup_warning = self.library.cleanup_staging()
        if cleanup_warning:
            report_error("staging_cleanup_failed", OSError())
        self.library_dialog = None
        self._closing = False
        self._pending_delete = None
        self.behavior = Behavior()
        self.behavior.automatic = settings.automatic
        self.player = AnimationPlayer()
        self.companion = None
        self.keyboard = KeyboardBuddy()
        self.keyboard_source = RawKeyboardActivity()
        self.keyboard_error = False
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
        self._kiss_pending = False
        self._press_global = None
        self._drag_moved = self._last_release_drag = False
        self.started = self.last_tick = time.monotonic()
        self.clock = SessionClock(self.started)
        self._power_suspended = self._session_locked = False
        self._session_handle = None
        self.system_notifications_available = False
        self.walk_remainder = 0.0
        self._resize_anchor = self._resize_position = None
        self._rendered_key = self._rendered_image = None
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
            self.menu.addAction(label, lambda checked=False, s=state: self.choose_basic_state(s))
        self.hamster_menu = self.menu.addMenu("Hành động hamster")
        self.hamster_menu.menuAction().setVisible(False)
        self.pause_action = self.menu.addAction("Tạm dừng")
        self.pause_action.setCheckable(True)
        self.pause_action.toggled.connect(self.set_paused)
        self.hide_action = self.menu.addAction("Ẩn thú cưng", self.toggle_pet_hidden)
        self.settings_menu = self.menu.addMenu("Cài đặt")
        self.auto_action = self.settings_menu.addAction("Tự đổi hành động")
        self.auto_action.setCheckable(True)
        self.auto_action.setChecked(settings.automatic)
        self.auto_action.toggled.connect(self.set_automatic)
        self.keyboard_action = self.settings_menu.addAction("Keyboard Buddy")
        self.keyboard_action.setCheckable(True)
        self.keyboard_action.toggled.connect(self.set_keyboard_buddy)
        self.keyboard_notice = self.settings_menu.addAction("Keyboard Buddy: thiếu clip keyboard_idle/type")
        self.keyboard_notice.setEnabled(False)
        self.keyboard_action.setEnabled(False)
        top = self.settings_menu.addAction("Luôn nổi")
        top.setCheckable(True)
        top.setChecked(settings.on_top)
        top.toggled.connect(self.toggle_top)
        sizes = self.settings_menu.addMenu("Kích thước")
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
        self.hide_action.setEnabled(self.can_hide())
        self.tray.activated.connect(self._tray_activated)
        self.menu.aboutToShow.connect(self._check_tray)
        self.tray_watchdog = QTimer(self)
        self.tray_watchdog.setInterval(5000)
        self.tray_watchdog.timeout.connect(self._check_tray)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(33)
        self.screen_timer = QTimer(self)
        self.screen_timer.setSingleShot(True)
        self.screen_timer.timeout.connect(self._reconcile_screens)
        self._screen_connections = []
        self._screen_window = None
        self._refresh_screen_watchers()
        QApplication.instance().screenAdded.connect(self._screen_topology_changed)
        QApplication.instance().screenRemoved.connect(self._screen_topology_changed)
        QApplication.instance().aboutToQuit.connect(self.save_settings)
        self._refresh_frame()

    def set_state(self, state):
        if self.companion:
            self.companion.controller.set_dragging(state == State.DRAG)
            self.companion.controller.cancel()
            self.companion.scheduler.defer()
            if state != State.DRAG:
                self.companion.scheduler.last_basic = State(state)
        self.behavior.set_state(state)
        self._sync_companion_menu()
        self._sync_keyboard()
        self._refresh_frame()

    def choose_basic_state(self, state):
        if self.keyboard.enabled:
            self.set_keyboard_buddy(False)
        self.set_state(state)

    def set_keyboard_buddy(self, enabled):
        supported = self.companion is not None and bool(self.companion.keyboard_players)
        enabled = bool(enabled) and supported and not self._closing
        if enabled == self.keyboard.enabled:
            self.keyboard_action.setChecked(enabled)
            return
        self.keyboard.set_enabled(enabled)
        self.keyboard_action.setChecked(enabled)
        self.auto_action.setEnabled(not enabled)
        if self.companion:
            controller = self.companion.controller
            if controller.priority == Priority.AUTOMATIC:
                controller.cancel()
            self.companion.scheduler.defer()
        self.behavior.set_state(State.IDLE)
        self.player.timeline.state = None
        self._sync_keyboard()
        self._refresh_frame()

    def _sync_keyboard(self):
        busy = self.library_dialog is not None and self.library_dialog.busy
        supported = self.companion is not None and bool(self.companion.keyboard_players)
        self.keyboard_action.setEnabled(supported and not self._closing)
        if not supported:
            self.keyboard_notice.setText("Keyboard Buddy: thiếu clip keyboard_idle/type")
            self.keyboard_notice.setVisible(True)
        elif not self.keyboard.enabled and not self.keyboard_error:
            self.keyboard_notice.setVisible(False)
        ready = (self.keyboard.enabled and supported and self.clock.running and
                 self.drag_offset is None and self.companion.controller.active is None
                 and not busy and not self._closing)
        try:
            if ready:
                if not self.keyboard_source.running:
                    self.keyboard.reset()
                    for player in self.companion.keyboard_players.values():
                        player.timeline.state = None
                    self.keyboard_source.start(int(self.winId()))
                    self.keyboard_error = False
                    self.keyboard_notice.setVisible(False)
            else:
                self.keyboard_source.stop()
                self.keyboard.reset()
        except OSError:
            self.keyboard_error = True
            self.keyboard.set_enabled(False)
            self.keyboard_action.setChecked(False)
            self.auto_action.setEnabled(True)
            self.keyboard_notice.setText("Keyboard Buddy: listener lỗi; tắt chế độ, thử bật lại")
            self.keyboard_notice.setVisible(True)

    def _clear_companion(self):
        if self.keyboard.enabled:
            self.set_keyboard_buddy(False)
        if self.companion:
            self.companion.clear()
            self.companion = None
        self.hamster_menu.clear()
        self.hamster_menu.menuAction().setVisible(False)
        self.auto_action.setText("Tự đổi hành động")
        self._sync_keyboard()

    def _sync_companion_menu(self):
        busy = self.library_dialog is not None and self.library_dialog.busy
        self.hamster_menu.menuAction().setEnabled(
            self.clock.running and self.drag_offset is None and not busy and not self._closing)

    def load_companion(self, directory):
        if self._closing:
            return False
        panel = self.show_library()
        from pet_app.desktop.companion import prepare_companion, CompanionPlayback
        def ready(result):
            if self._closing:
                return
            model, prepared = result
            playback = CompanionPlayback(model, prepared)
            old_anchor = self.player.geometry(self.width())
            anchor = self.x()+old_anchor.anchor_x, self.y()+old_anchor.anchor_y
            try:
                self.player.adopt(prepared["base"])
            except Exception:
                playback.clear()
                raise
            self._clear_companion()
            self.companion = playback
            self.keyboard_error = False
            self.auto_action.setText("Tự đổi hành động hamster")
            new_anchor = self.player.geometry(self.width())
            self.move(round(anchor[0]-new_anchor.anchor_x), round(anchor[1]-new_anchor.anchor_y))
            self.keep_on_screen()
            self._resize_anchor = self._resize_position = None
            self.active_pet_id = None  # Session-only; preserve saved library choice.
            panel.active_id = None
            self.behavior.set_state(State.DRAG if self.drag_offset is not None else State.IDLE)
            playback.controller.set_dragging(self.drag_offset is not None)
            labels = {"wheel_run": "Wheel Run", "drink_break": "Drink Break",
                      "nap_time": "Nap Time", "pancake_pose": "Pancake Pose",
                      "tiny_kiss": "Tiny Kiss", "desk_supervisor": "Desk Supervisor"}
            for name in playback.players:
                self.hamster_menu.addAction(labels[name], lambda checked=False, n=name: self.play_companion_action(n))
            self.hamster_menu.menuAction().setVisible(bool(playback.players))
            self.tray.setIcon(self.pet_icon())
            panel.status.setText("Đã nạp companion local cho phiên này; chọn Hành động hamster từ menu.")
            panel.hide()
            self._sync_updates()
            self._refresh_frame(force=True)
        return panel.run_job(lambda cancel, progress: prepare_companion(directory, cancel, progress),
                             ready, "Đang nạp companion local…")

    def play_companion_action(self, name, priority=Priority.MANUAL):
        if self.keyboard.enabled and priority == Priority.AUTOMATIC:
            return False
        if (not self.companion or self._closing or
                self.library_dialog is not None and self.library_dialog.busy):
            return False
        controller = self.companion.controller
        previous = controller.active
        if not controller.request(name, priority):
            return False
        if previous != controller.active:
            self.companion.scheduler.started(name)
            self.behavior.set_state(State.IDLE)
            player = self.companion.players[name]
            player.timeline.state = None
            player.timeline.select("idle", 0.)
        self._sync_keyboard()
        self._refresh_frame()
        return True

    def _render_source(self):
        if self.companion and self.companion.controller.active:
            controller = self.companion.controller
            return self.companion.players[controller.active], "idle", controller.elapsed, controller.active
        if self.keyboard.enabled and self.companion and self.drag_offset is None:
            state = self.keyboard.state
            return self.companion.keyboard_players[state], "idle", self.keyboard.elapsed, state
        return self.player, self.behavior.state, self.clock.elapsed, None

    def _refresh_frame(self, force=False):
        """Prepare pixels/mask BEFORE Qt computes the next paint's clip region."""
        player, state, elapsed, action = self._render_source()
        key = (action, player.frame_key(state, elapsed, self.behavior.direction, self.width()))
        changed = key != self._rendered_key
        if changed:
            image = QPixmap(self.size())
            image.fill(Qt.GlobalColor.transparent)
            painter = QPainter(image)
            player.paint(painter, self.width(), state, elapsed, self.behavior.direction)
            painter.end()
            # Publish before setMask, which can cause native expose events.
            self._rendered_key, self._rendered_image = key, image
            mask = QRegion(image.mask())
            if mask != self.mask():
                self.setMask(mask)
        if changed or force:
            # Dirty the entire NEW shape, including pixels outside the old mask.
            self.update(self.rect())
        return changed

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self._rendered_image is not None:
            self._refresh_frame(force=True)

    def set_automatic(self, enabled):
        self.behavior.automatic = self.settings.automatic = bool(enabled)
        if self.companion:
            self.companion.scheduler.defer()
            if not enabled and self.companion.controller.priority == Priority.AUTOMATIC:
                self.companion.controller.cancel()
                self.behavior.set_state(State.IDLE)
                self.player.timeline.state = None
                self._refresh_frame()
        self.auto_action.setChecked(bool(enabled))
        self.save_settings()

    def _sync_updates(self):
        self.last_tick = self.clock.last
        if self.companion:
            controller = self.companion.controller
            for reason, enabled in (("pause", self.clock.paused), ("hidden", self.clock.hidden),
                                    ("sleep", self._power_suspended), ("lock", self._session_locked)):
                controller.suspend(reason, enabled)
        self._sync_companion_menu()
        self._sync_keyboard()
        if self.clock.running:
            self.timer.start(33)
        else:
            self.timer.stop()

    def set_paused(self, paused):
        if self.clock.paused == bool(paused):
            return
        self.clock.set_paused(paused, time.monotonic())
        self.pause_action.setChecked(bool(paused))
        self._sync_updates()
        self._refresh_frame(force=True)

    def can_hide(self):
        return QSystemTrayIcon.isSystemTrayAvailable() and self.tray.isVisible()

    def toggle_pet_hidden(self):
        self.set_pet_hidden(not self.clock.hidden)

    def set_pet_hidden(self, hidden):
        if hidden and not self.can_hide():
            self.hide_action.setEnabled(False)
            return False
        self.clock.set_hidden(hidden, time.monotonic())
        self._sync_updates()
        self.hide_action.setText("Hiện thú cưng" if hidden else "Ẩn thú cưng")
        if hidden:
            self.hide()
            self.tray_watchdog.start()
        else:
            self.tray_watchdog.stop()
            self.keep_on_screen()
            self.show()
            self._refresh_frame(force=True)
        return True

    def _check_tray(self):
        if QSystemTrayIcon.isSystemTrayAvailable() and not self.tray.isVisible():
            self.tray.show()  # Explorer/tray may have returned since app startup.
        available = self.can_hide()
        if self.clock.hidden and not available:
            self.set_pet_hidden(False)
        self.hide_action.setEnabled(available)

    def _tray_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.set_pet_hidden(False)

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
            self._clear_companion()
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
            self._refresh_frame(force=True)
            if after:
                after()
        return panel.run_job(lambda cancel, progress: prepare_pet(entry.root, cancel, progress),
                             ready, f"Đang nạp {entry.name}…")

    def choose_package(self):
        self.show_library().choose_file()

    def _library_busy_changed(self, busy):
        self.import_action.setEnabled(not busy)
        self._sync_companion_menu()
        self._sync_keyboard()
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
        areas = []
        for screen in QApplication.screens():
            area = screen.availableGeometry()
            areas.append(Box(area.x(), area.y(), area.width(), area.height()))
        placed = place_window(Box(self.x(), self.y(), self.width(), self.height()), areas)
        if (placed.width, placed.height) != (self.width(), self.height()):
            self.setFixedSize(placed.width, placed.height)
        self.move(placed.x, placed.y)

    def _refresh_screen_watchers(self):
        for signal in self._screen_connections:
            try:
                signal.disconnect(self._schedule_screen_reconcile)
            except (RuntimeError, TypeError):
                pass  # The OS may already have destroyed a removed QScreen.
        self._screen_connections = []
        for screen in QApplication.screens():
            for signal in (screen.availableGeometryChanged, screen.geometryChanged, screen.logicalDotsPerInchChanged):
                signal.connect(self._schedule_screen_reconcile)
                self._screen_connections.append(signal)

    def _screen_topology_changed(self, *args):
        self._refresh_screen_watchers()
        self._schedule_screen_reconcile()

    def _schedule_screen_reconcile(self, *args):
        self.screen_timer.start(0)  # Coalesce geometry/DPI bursts into one reconciliation.

    def _reconcile_screens(self):
        self.keep_on_screen()
        self._resize_anchor = self._resize_position = None
        self._refresh_frame(force=True)

    def showEvent(self, event):
        self._refresh_frame(force=True)
        super().showEvent(event)
        handle = self.windowHandle()
        if handle is not self._screen_window:
            if self._screen_window is not None:
                try:
                    self._screen_window.screenChanged.disconnect(self._schedule_screen_reconcile)
                except (RuntimeError, TypeError):
                    pass
            self._screen_window = handle
            if handle is not None:
                handle.screenChanged.connect(self._schedule_screen_reconcile)
        self._register_session_notifications()
        self._sync_keyboard()

    def _register_session_notifications(self):
        if sys.platform != "win32" or QApplication.platformName() != "windows":
            return
        import ctypes
        from ctypes import wintypes
        handle = int(self.winId())
        if self._session_handle == handle:
            return
        self._unregister_session_notifications()
        try:
            register = ctypes.WinDLL("wtsapi32", use_last_error=True).WTSRegisterSessionNotification
            register.argtypes = [wintypes.HWND, wintypes.DWORD]
            register.restype = wintypes.BOOL
            self.system_notifications_available = bool(register(handle, 0))
            if self.system_notifications_available:
                self._session_handle = handle
            else:
                report_error("session_notifications_failed", OSError())
        except OSError as error:
            report_error("session_notifications_failed", error)
            self.system_notifications_available = False

    def _unregister_session_notifications(self):
        if self._session_handle is not None:
            import ctypes
            from ctypes import wintypes
            try:
                unregister = ctypes.WinDLL("wtsapi32").WTSUnRegisterSessionNotification
                unregister.argtypes = [wintypes.HWND]
                unregister.restype = wintypes.BOOL
                unregister(self._session_handle)
            except OSError as error:
                report_error("session_unregister_failed", error)
            self._session_handle = None
        self.system_notifications_available = False

    def handle_system_event(self, event):
        if event == "sleep":
            self._power_suspended = True
        elif event == "wake":
            self._power_suspended = False
        elif event == "lock":
            self._session_locked = True
        elif event == "unlock":
            self._session_locked = False
        else:
            return
        self.clock.set_suspended(self._power_suspended or self._session_locked, time.monotonic())
        self._sync_updates()
        if event in ("wake", "unlock"):
            self._schedule_screen_reconcile()

    def nativeEvent(self, event_type, message):
        if sys.platform == "win32":
            import ctypes
            from ctypes import wintypes
            native = wintypes.MSG.from_address(int(message))
            self.keyboard_source.handle(native.message, native.lParam)
            event = session_event(native.message, native.wParam)
            if event is not None:
                self.handle_system_event(event)
        return False, 0

    def reset_position(self):
        if self.clock.hidden:
            self.set_pet_hidden(False)
        area = QApplication.primaryScreen().availableGeometry()
        self.move(area.right() - self.width() - 30, area.bottom() - self.height())
        self.keep_on_screen()

    def toggle_top(self, enabled):
        visible = self.isVisible()
        try:
            self.keyboard_source.stop()  # HWND may be recreated below.
        except OSError:
            self.set_keyboard_buddy(False)
        self.settings.on_top = enabled
        self._unregister_session_notifications()  # Flags may recreate the HWND.
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, enabled)
        if visible:
            self.show()
        self._sync_keyboard()
        self.save_settings()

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
        self._refresh_frame(force=True)
        self.save_settings()

    def tick(self):
        now = time.monotonic()
        dt = self.clock.advance(now)
        self.last_tick = now
        if not self.clock.running:
            return
        self._sync_keyboard()
        if self.keyboard.enabled and self.keyboard_source.running:
            try:
                latest, count = self.keyboard_source.drain()
                self.keyboard.advance(dt, count if 0 <= now - latest <= STOP_DELAY else 0)
            except OSError:
                self.set_keyboard_buddy(False)
                self.keyboard_error = True
                self.keyboard_notice.setText("Keyboard Buddy: không đọc được hoạt động; đã tắt")
                self.keyboard_notice.setVisible(True)
        playing = self.companion is not None and self.companion.controller.active is not None
        if self.companion and self.drag_offset is None and not self.keyboard.enabled:
            self.companion.scheduler.advance(dt)
        if playing:
            self.companion.controller.advance(dt)
            if self.companion.controller.active is None:
                busy = self.library_dialog is not None and self.library_dialog.busy
                if self.settings.automatic and not self.keyboard.enabled and not busy and not self._closing:
                    self.behavior.set_state(self.companion.scheduler.begin_break())
                    if self.behavior.state == State.WALK:
                        self.behavior.direction = self.companion.scheduler.rng.choice((-1, 1))
                else:
                    self.behavior.set_state(State.IDLE)
                    self.companion.scheduler.defer()
                self.player.timeline.state = None
                self._sync_keyboard()
        else:
            if self.companion:
                busy = self.library_dialog is not None and self.library_dialog.busy
                if self.settings.automatic and not self.keyboard.enabled and self.drag_offset is None and not busy and not self._closing:
                    name = self.companion.scheduler.choose(self.companion.controller.available)
                    if name is not None:
                        playing = self.play_companion_action(name, Priority.AUTOMATIC)
                    else:
                        state = self.companion.scheduler.choose_basic()
                        if state is not None:
                            self.behavior.set_state(state)
                            if state == State.WALK:
                                self.behavior.direction = self.companion.scheduler.rng.choice((-1, 1))
            else:
                self.behavior.tick(dt)
        if not playing and not self.keyboard.enabled and self.behavior.state == State.WALK and self.drag_offset is None:
            self.walk_remainder += 45 * dt * self.behavior.direction
            step = int(self.walk_remainder)
            self.walk_remainder -= step
            previous = self.x()
            self.move(self.x() + step, self.y())
            self.keep_on_screen()
            if step and self.x() == previous:
                self.behavior.direction *= -1
        self._refresh_frame()

    def paintEvent(self, event):
        painter = QPainter(self)
        if self._rendered_image is not None:
            painter.drawPixmap(0, 0, self._rendered_image)
        painter.end()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._kiss_pending = False
            self._press_global = event.globalPosition().toPoint()
            self._drag_moved = False
            self.drag_offset = event.globalPosition().toPoint() - self.pos()
            self.set_state(State.DRAG)

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            previous_drag = self._last_release_drag
            self.mousePressEvent(event)
            self._kiss_pending = (not previous_drag and self.companion is not None
                                  and "tiny_kiss" in self.companion.players)
        else:
            super().mouseDoubleClickEvent(event)

    def mouseMoveEvent(self, event):
        if self.drag_offset is not None:
            if (self._press_global is not None and
                    (event.globalPosition().toPoint() - self._press_global).manhattanLength()
                    >= QApplication.startDragDistance()):
                self._drag_moved = True
                self._kiss_pending = False
            self.move(event.globalPosition().toPoint() - self.drag_offset)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.drag_offset is not None:
            kiss = self._kiss_pending and not self._drag_moved
            self._last_release_drag = self._drag_moved
            self._kiss_pending = False
            self._press_global = None
            self.drag_offset = None
            self.keep_on_screen()
            self.set_state(State.IDLE)
            if kiss:
                self.play_companion_action("tiny_kiss")

    def contextMenuEvent(self, event):
        self.menu.popup(event.globalPos())

    def save_settings(self):
        self.settings.x, self.settings.y = self.x(), self.y()
        self.settings.size = self.width()
        try:
            self.settings.save(self.settings_path)
            return True
        except OSError as error:
            report_error("settings_save_failed", error)
            return False

    def closeEvent(self, event):
        if self.library_dialog and self.library_dialog.busy:
            self._closing = True
            self.library_dialog.cancel_pending()
            event.ignore()
            return
        self.timer.stop()
        self.tray_watchdog.stop()
        self.screen_timer.stop()
        self._unregister_session_notifications()
        self.tray.hide()
        if self.library_dialog:
            self.library_dialog.hide()
        self._clear_companion()
        self.player.clear()
        self._rendered_key = self._rendered_image = None
        QApplication.instance().quit()
        event.accept()
