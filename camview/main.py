import sys

from PySide6.QtWidgets import QApplication

from camview.ui.main_window import MainWindow


def main() -> None:
    app = QApplication(sys.argv)
    app.setApplicationName("CamView Linux")
    app.setOrganizationName("CamView")
    app.setStyle("Fusion")

    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
