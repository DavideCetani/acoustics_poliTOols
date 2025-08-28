from PyQt6 import QtWidgets
from components.main_window import MainWindow  # Import MainWindow from main_window.py
from components.splash_screen import SplashScreen
from PyQt6.QtCore import QTimer
from PyQt6.QtGui import QFontDatabase
import os

if __name__ == "__main__":
    import sys
    from PyQt6.QtCore import Qt

    app = QtWidgets.QApplication(sys.argv)

    # Register the Poppins font using relative paths
    base_path = os.path.dirname(__file__)
    QFontDatabase.addApplicationFont(os.path.join(base_path, "assets/fonts/Poppins/Poppins-Regular.ttf"))
    QFontDatabase.addApplicationFont(os.path.join(base_path, "assets/fonts/Poppins/Poppins-Bold.ttf"))
    QFontDatabase.addApplicationFont(os.path.join(base_path, "assets/fonts/Poppins/Poppins-Italic.ttf"))

    # Show the splash screen
    splash = SplashScreen()
    splash.show_splash(duration=3000)
    
    with open(os.path.join(base_path, "style.qss"), "r") as file:
        app.setStyleSheet(file.read())
    
    # Keep a reference to the main window
    def show_main_window():
        global main_window
        main_window = MainWindow()
        main_window.showMaximized()
        splash.close()

    splash_screen_duration = 2000
    QTimer.singleShot(splash_screen_duration, show_main_window)  # Show main window after splash duration
    sys.exit(app.exec())
