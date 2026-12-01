from math import ceil, sqrt

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from camview.cameras.onvif import discover_onvif
from camview.database.manager import CameraDatabase
from camview.ui.camera_dialog import CameraDialog
from camview.ui.camera_grid import CameraTile
from camview.video.stream_worker import StreamWorker


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("CamView Linux")
        self.resize(1200, 760)
        self.db = CameraDatabase()
        self.workers = {}
        self.tiles = {}
        self.view_limit = 4
        self.dynamic_layout = True

        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(10)

        toolbar = QHBoxLayout()
        brand = QLabel("CAMVIEW")
        brand.setStyleSheet("font-size:20px;font-weight:700;letter-spacing:2px;")
        toolbar.addWidget(brand)
        toolbar.addStretch()

        self.layout_combo = QComboBox()
        self.layout_combo.addItem("Grade dinâmica", True)
        self.layout_combo.addItem("Posições fixas", False)
        self.layout_combo.currentIndexChanged.connect(self.change_layout)
        toolbar.addWidget(self.layout_combo)

        self.count_combo = QComboBox()
        self.count_combo.addItems(["1 câmera", "2 câmeras", "4 câmeras"])
        self.count_combo.setCurrentIndex(2)
        self.count_combo.currentIndexChanged.connect(self.change_count)
        toolbar.addWidget(self.count_combo)

        add_btn = QPushButton("＋ Adicionar")
        add_btn.clicked.connect(self.add_camera)
        toolbar.addWidget(add_btn)

        onvif_btn = QPushButton("Descobrir ONVIF")
        onvif_btn.clicked.connect(self.scan_onvif)
        toolbar.addWidget(onvif_btn)

        fullscreen_btn = QPushButton("Tela cheia")
        fullscreen_btn.clicked.connect(self.toggle_fullscreen)
        toolbar.addWidget(fullscreen_btn)
        root.addLayout(toolbar)

        self.summary = QLabel("Pronto para adicionar câmeras")
        self.summary.setStyleSheet("color:#9aa7b4;")
        root.addWidget(self.summary)

        self.grid_host = QWidget()
        self.grid = QGridLayout(self.grid_host)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setSpacing(9)
        root.addWidget(self.grid_host, 1)

        self.setStyleSheet("""
            QMainWindow, QWidget { background:#111922; color:#e7edf4; }
            QPushButton, QComboBox {
                background:#263545; border:1px solid #3b4c5e;
                border-radius:5px; padding:7px 11px;
            }
            QPushButton:hover { background:#34495e; }
            QComboBox QAbstractItemView { background:#263545; }
        """)
        self.refresh_cameras()

    def refresh_cameras(self) -> None:
        for worker in list(self.workers.values()):
            worker.stop()
        self.workers.clear()
        self.tiles.clear()

        while self.grid.count():
            item = self.grid.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        cameras = self.db.list_cameras()
        visible = cameras[: self.view_limit]
        if not visible:
            empty = QLabel(
                "Nenhuma câmera cadastrada\nUse “＋ Adicionar” para começar."
            )
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty.setStyleSheet("color:#91a1b1;font-size:18px;")
            self.grid.addWidget(empty, 0, 0)
        else:
            if self.dynamic_layout:
                cols = max(1, ceil(sqrt(len(visible))))
            else:
                cols = 2 if self.view_limit > 1 else 1

            for index, camera in enumerate(visible):
                tile = CameraTile(camera)
                self.tiles[camera["id"]] = tile
                self.grid.addWidget(tile, index // cols, index % cols)

                worker = StreamWorker(camera["url"], self)
                worker.frame_ready.connect(tile.set_frame)
                worker.status_changed.connect(tile.set_status)
                worker.error_occurred.connect(
                    lambda message, name=camera["name"]: self.log_error(
                        name, message
                    )
                )
                self.workers[camera["id"]] = worker
                worker.start()

        self.summary.setText(
            f"{len(visible)} de {len(cameras)} câmera(s) exibida(s) "
            f"• limite da grade: {self.view_limit}"
        )

    def add_camera(self) -> None:
        dialog = CameraDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            name, url = dialog.values()
            self.db.add_camera(name, url)
            self.refresh_cameras()

    def change_count(self, index: int) -> None:
        self.view_limit = [1, 2, 4][index]
        self.refresh_cameras()

    def change_layout(self, index: int) -> None:
        self.dynamic_layout = bool(self.layout_combo.currentData())
        self.refresh_cameras()

    def toggle_fullscreen(self) -> None:
        self.showNormal() if self.isFullScreen() else self.showFullScreen()

    def log_error(self, name: str, message: str) -> None:
        self.statusBar().showMessage(f"{name}: {message}", 5000)

    def scan_onvif(self) -> None:
        try:
            devices = discover_onvif(timeout=5)
        except Exception as exc:
            QMessageBox.warning(self, "Descoberta ONVIF", str(exc))
            return

        dialog = QDialog(self)
        dialog.setWindowTitle("Dispositivos ONVIF encontrados")
        dialog.resize(600, 300)
        layout = QVBoxLayout(dialog)
        listing = QListWidget()

        for device in devices:
            listing.addItem(f'{device["name"]} — {device["address"]}')

        layout.addWidget(listing)
        note = QLabel(
            "A descoberta identifica dispositivos na rede. Nesta versão inicial, "
            "cadastre a URL RTSP manualmente."
        )
        note.setWordWrap(True)
        layout.addWidget(note)

        close_btn = QPushButton("Fechar")
        close_btn.clicked.connect(dialog.accept)
        layout.addWidget(close_btn)

        if not devices:
            listing.addItem("Nenhum dispositivo ONVIF encontrado.")
        dialog.exec()

    def closeEvent(self, event) -> None:
        for worker in list(self.workers.values()):
            worker.stop()
        event.accept()
