from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)


class CameraTile(QWidget):
    def __init__(self, camera, parent=None) -> None:
        super().__init__(parent)
        self.camera = camera
        self.setObjectName("CameraTile")
        self.setMinimumSize(220, 140)
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        self.video = QLabel("Aguardando vídeo…")
        self.video.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.video.setMinimumSize(160, 100)
        self.video.setStyleSheet("background:#101820;color:#aab7c4;border:0;")

        self.title = QLabel(camera["name"])
        self.status = QLabel("Aguardando…")
        self.status.setStyleSheet("color:#9aa7b4;font-size:11px;")

        outer = QVBoxLayout(self)
        outer.setContentsMargins(6, 6, 6, 6)
        outer.setSpacing(4)

        header = QHBoxLayout()
        header.addWidget(self.title)
        header.addStretch()
        header.addWidget(self.status)
        outer.addLayout(header)
        outer.addWidget(self.video, 1)

        self.setStyleSheet(
            "#CameraTile {background:#1b2632;border:1px solid #344454;border-radius:7px;}"
            "QLabel {color:#e5edf5;}"
        )

    def set_frame(self, image) -> None:
        pixmap = QPixmap.fromImage(image)
        self.video.setPixmap(
            pixmap.scaled(
                self.video.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        )

    def resizeEvent(self, event) -> None:
        pixmap = self.video.pixmap()
        if pixmap:
            self.video.setPixmap(
                pixmap.scaled(
                    self.video.size(),
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
            )
        super().resizeEvent(event)

    def set_status(self, status: str) -> None:
        self.status.setText(status)
