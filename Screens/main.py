from PyQt6.QtWidgets import QApplication
from MainWindow import MainWindow


def run():
    app = QApplication([])
    window = MainWindow()
    window.show()

    app.exec()


if __name__ == "__main__":
    run()
