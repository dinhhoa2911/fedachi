"""Small native Windows-friendly local library UI."""
from PySide6.QtCore import QSize, Qt, Signal, Slot
from PySide6.QtGui import QIcon, QImageReader, QPixmap
from PySide6.QtWidgets import (QDialog, QFileDialog, QHBoxLayout, QLabel, QListWidget,
                              QListWidgetItem, QProgressBar, QPushButton, QVBoxLayout)

from pet_app.desktop.jobs import Job


class LibraryDialog(QDialog):
    activateRequested = Signal(str)
    deleteRequested = Signal(str)
    busyChanged = Signal(bool)

    def __init__(self, library, parent=None):
        super().__init__(parent)
        self.library = library
        self.worker = None
        self._callback = None
        self.active_id = None
        self.setWindowTitle("Thư viện thú cưng • Cá nhân")
        self.resize(520, 440)
        self.list = QListWidget()
        self.list.setIconSize(QSize(72, 72))
        self.list.setMinimumHeight(180)
        self.status = QLabel("Chọn thú cưng hoặc nhập gói .petpack từ máy.")
        self.status.setTextFormat(Qt.TextFormat.PlainText)
        self.status.setWordWrap(True)
        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.hide()
        self.import_button = QPushButton("Nhập .petpack…")
        self.activate_button = QPushButton("Sử dụng")
        self.delete_button = QPushButton("Xóa…")
        self.cancel_button = QPushButton("Hủy thao tác")
        self.cancel_button.hide()
        buttons = QHBoxLayout()
        for button in (self.import_button, self.activate_button, self.delete_button):
            buttons.addWidget(button)
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Thú cưng trên máy • Không cần tài khoản hoặc kết nối mạng"))
        layout.addWidget(self.list)
        layout.addLayout(buttons)
        layout.addWidget(self.progress)
        layout.addWidget(self.status)
        layout.addWidget(self.cancel_button)
        self.import_button.clicked.connect(self.choose_file)
        self.activate_button.clicked.connect(self.request_activation)
        self.delete_button.clicked.connect(self.request_delete)
        self.cancel_button.clicked.connect(self.cancel_pending)
        self.list.currentItemChanged.connect(self.update_buttons)
        self.list.itemDoubleClicked.connect(self.request_activation)
        self.refresh()

    @property
    def busy(self):
        return self.worker is not None

    def selected_id(self):
        item = self.list.currentItem()
        return item.data(Qt.ItemDataRole.UserRole) if item else None

    def refresh(self, select_id=None):
        selected = select_id or self.selected_id() or self.active_id
        self.list.clear()
        for entry in self.library.list_entries():
            origin = "Mẫu đi kèm" if entry.bundled else "Đã nhập"
            active = " • Đang dùng" if entry.pet_id == self.active_id else ""
            item = QListWidgetItem(f"{entry.name}{active}\n{origin} • v{entry.format_version} • {entry.pet_id}")
            item.setData(Qt.ItemDataRole.UserRole, entry.pet_id)
            reader = QImageReader(str(entry.preview))
            reader.setScaledSize(QSize(72, 72))
            image = reader.read()
            device = reader.device()
            if device is not None:
                device.close()
            if not image.isNull():
                item.setIcon(QIcon(QPixmap.fromImage(image)))
            self.list.addItem(item)
            if entry.pet_id == selected:
                self.list.setCurrentItem(item)
        if self.list.currentRow() < 0 and self.list.count():
            self.list.setCurrentRow(0)
        if self.library.issues:
            self.status.setText(f"Bỏ qua {len(self.library.issues)} gói lỗi. Các gói hợp lệ vẫn sử dụng được.")
        self.update_buttons()

    def update_buttons(self, *args):
        pet_id = self.selected_id()
        self.import_button.setEnabled(not self.busy)
        self.list.setEnabled(not self.busy)
        self.activate_button.setEnabled(not self.busy and pet_id is not None)
        entry = self.library.get(pet_id) if pet_id else None
        self.delete_button.setEnabled(not self.busy and entry is not None and not entry.bundled)

    def choose_file(self):
        if self.busy:
            return False
        filename, _ = QFileDialog.getOpenFileName(self, "Nhập thú cưng", "", "Petpack (*.petpack)")
        if not filename:
            return False
        return self.start_import(filename)

    def start_import(self, filename):
        def imported(entry):
            self.refresh(entry.pet_id)
            self.status.setText(f"Đã nhập {entry.name}. Chọn Sử dụng để kích hoạt.")
        return self.run_job(lambda cancel, progress: self.library.import_package(filename, cancel, progress),
                            imported, "Đang kiểm tra và nhập gói…")

    def run_job(self, function, callback, message):
        if self.busy:
            return False
        self.worker = Job(function, self)
        self._callback = callback
        self.status.setText(message)
        self.progress.setValue(0)
        self.progress.show()
        self.cancel_button.show()
        self.worker.progress.connect(self.progress.setValue)
        self.worker.succeeded.connect(self._succeeded)
        self.worker.failed.connect(self._failed)
        self.worker.finished.connect(self._finished)
        self.update_buttons()
        self.busyChanged.emit(True)
        self.worker.start()
        return True

    @Slot(object)
    def _succeeded(self, result):
        try:
            self._callback(result)
            self.progress.setValue(100)
        except Exception as error:
            self._failed(str(error))

    @Slot(str)
    def _failed(self, message):
        self.status.setText(f"Không hoàn tất thao tác: {message}")

    @Slot()
    def _finished(self):
        worker, self.worker = self.worker, None
        self._callback = None
        self.cancel_button.hide()
        self.update_buttons()
        if worker:
            worker.deleteLater()
        self.busyChanged.emit(False)

    def cancel_pending(self):
        if self.worker:
            self.worker.cancel()
            self.status.setText("Đang hủy và dọn dữ liệu tạm…")

    def request_activation(self, *args):
        if not self.busy and self.selected_id():
            self.activateRequested.emit(self.selected_id())

    def request_delete(self):
        if not self.busy and self.delete_button.isEnabled() and self.selected_id():
            self.deleteRequested.emit(self.selected_id())

    def closeEvent(self, event):
        if self.busy:
            self.hide()  # Keep the owned worker alive; closing the app cancels it.
            event.ignore()
        else:
            super().closeEvent(event)
