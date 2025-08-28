from PyQt6.QtWidgets import QSplashScreen, QLabel, QVBoxLayout, QWidget
from PyQt6.QtGui import QGuiApplication
from PyQt6.QtCore import Qt, QTimer

class SplashScreen(QSplashScreen):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Dialog)
        self.setStyleSheet("background-color: #121212; color: #ffffff;")
        self.setFixedSize(400, 200)

        # Center the splash screen on the screen
        screen_geometry = QGuiApplication.primaryScreen().geometry()
        self.move(
            screen_geometry.center().x() - self.width() // 2,
            screen_geometry.center().y() - self.height() // 2
        )

        # Create content for the splash screen
        content = QWidget(self)
        layout = QVBoxLayout(content)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        app_name_label = QLabel("Room Modes 3D")
        app_name_label.setStyleSheet("font-size: 24px; font-weight: bold;")
        layout.addWidget(app_name_label)

        by_label = QLabel("By Polito")
        by_label.setStyleSheet("font-size: 16px;")
        layout.addWidget(by_label)

        author_label = QLabel("Riccardo Giovanni Rosso")
        author_label.setStyleSheet("font-size: 14px;")
        layout.addWidget(author_label)

        content.setLayout(layout)
        content.setGeometry(0, 0, 400, 200)

    def show_splash(self, duration=3000):
        self.show()
        QTimer.singleShot(duration, self.close)