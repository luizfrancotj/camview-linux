from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLineEdit,
    QMessageBox,
)

from camview.cameras.rtsp import validate_rtsp_url


class CameraDialog(QDialog):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Adicionar câmera")
        self.setMinimumWidth(440)

        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Ex.: Entrada")
        self.url_edit = QLineEdit()
        self.url_edit.setPlaceholderText(
            "rtsp://usuario:senha@192.168.1.10:554/..."
        )

        layout = QFormLayout(self)
        layout.addRow("Nome:", self.name_edit)
        layout.addRow("URL RTSP:", self.url_edit)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept_checked)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def accept_checked(self) -> None:
        if not self.name_edit.text().strip():
            QMessageBox.warning(self, "Dados incompletos", "Informe um nome.")
            return
        if not validate_rtsp_url(self.url_edit.text()):
            QMessageBox.warning(
                self,
                "URL inválida",
                "Informe uma URL iniciada por rtsp:// ou rtsps://.",
            )
            return
        self.accept()

    def values(self):
        return self.name_edit.text().strip(), self.url_edit.text().strip()
