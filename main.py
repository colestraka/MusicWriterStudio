
import sys

from PySide6.QtWidgets import QApplication
from gui.app import MusicWriterApp


def main():
    app = QApplication(sys.argv)

    window = MusicWriterApp()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
